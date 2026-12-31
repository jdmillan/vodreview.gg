"""Run the review page on this computer only.

Run: .venv/bin/python scripts/serve.py   then open http://localhost:8431

The page sends still images from the end of a clip. Claude reads them twice and
the answer goes back. Nothing is saved. Every clip read costs API credits.
"""
import base64
import json
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from check_pro_rounds import video_key
from match_round import DATA, link, load, matches, reason
from read_clip import ADVICE, ADVICE_PROMPT, ADVICE_SCHEMA, FIELDS, READS, ROOT, advice, load_env, merge, read_once

WEB = DATA.parent / "web"  # only this folder is served, never .env or clips
MAX_FRAMES, MAX_BYTES = 40, 30_000_000


def result(data, rounds):
    """Turn a filled-in form into what the page shows. Unknown values become blank."""
    form = {}
    for name, options in FIELDS.items():
        value = str(data.get(name, "")).strip()
        form[name] = value if options is None or value in options else ""
    rows, problem = matches(form, rounds)
    answer = {"did": form["what_player_did"], "reason": reason(form["what_player_did"]), "problem": problem, "pros": [], "read": form,
              "advice": {name: str(data.get(name, "")) for name in ADVICE}}
    for row in rows:
        site, video_id = video_key(row["video_url"])
        answer["pros"].append({
            "name": row["pro_name"], "agent": row["agent"], "decision": row["decision"], "location": row["location"],
            "source": row["source"], "why": row["pro_reason"], "link": link(row),
            "youtube": video_id if site != "twitch" else "", "start": int(row["timestamp_seconds"]),
            "end": int(row["end_seconds"]) if row["end_seconds"] else None,  # the video plays on if nobody logged it
            "players": f"{row['allies_alive']}v{row['enemies_alive']}",
            "other_agent": row["agent"].lower() != form["agent"].lower()})
    return answer


def make_client():
    import anthropic  # here so the example and the tests run without it
    load_env(ROOT / ".env")
    return anthropic.Anthropic()


def read_frames(client, frames):
    """Turn base64 JPEGs from the page into a form plus advice. Fields Claude is unsure of stay blank."""
    if not isinstance(frames, list) or not 0 < len(frames) <= MAX_FRAMES:
        raise ValueError("wrong number of frames")
    images = [base64.b64decode(frame, validate=True) for frame in frames]
    if not all(image.startswith(b"\xff\xd8") for image in images):
        raise ValueError("not JPEG images")
    reads = [read_once(client, images, ADVICE_SCHEMA, ADVICE_PROMPT) for _ in range(READS)]
    form, unsure = merge(reads)
    print("Read:", form, "| unsure:", unsure)
    return form | advice(reads, form)


class Handler(SimpleHTTPRequestHandler):
    def reply(self, status, data):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        try:
            size = int(self.headers.get("Content-Length", 0))
            # Requiring JSON stops other websites from posting here and spending credits.
            ok = self.headers.get("Content-Type") == "application/json" and 0 < size < MAX_BYTES
            data = json.loads(self.rfile.read(size)) if ok else None
        except ValueError:
            data = None
        if self.path not in ("/match", "/read") or not isinstance(data, dict):
            return self.reply(400, {"error": "bad request"})
        if self.path == "/read":
            try:
                data = read_frames(make_client(), data.get("frames"))
            except Exception as error:  # the page needs an answer whatever went wrong
                print(f"ERROR reading a clip: {type(error).__name__}: {error}")
                return self.reply(502, {"error": "The AI couldn't read this clip. Try again in a minute."})
        self.reply(200, result(data, load(DATA / "pro_rounds.csv")))

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8431))
    print(f"Open http://localhost:{port}")
    ThreadingHTTPServer.request_queue_size = 64  # the default of 5 drops files when a page loads many at once
    ThreadingHTTPServer(("127.0.0.1", port), partial(Handler, directory=WEB)).serve_forever()
