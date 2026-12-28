"""Run: PYTHONPATH=scripts .venv/bin/python tests/test_api.py   (FAKE videos and FAKE AI answers, no API cost)"""
import json
import subprocess
import tempfile
from pathlib import Path
from types import SimpleNamespace as Obj

import anthropic
import httpx
from fastapi.testclient import TestClient

import api
from round_record import ClipRead, SeenEnemy, Teammate, ai_schema

LISTS = {"teammates", "enemies"}
BLANK = {name: "unknown" for name in ClipRead.model_fields if name not in LISTS} | {"teammates": [], "enemies": []}
MATE = dict.fromkeys(Teammate.model_fields, "unknown") | {"agent": "Sova", "location": "dead"}
FOE = dict.fromkeys(SeenEnemy.model_fields, "unknown") | {"agent": "Neon"}
FULL = BLANK | {"map": "Haven", "side": "defending", "allies_alive": "3", "teammates": [MATE], "enemies": [FOE],
                "player_action": "peeked or left cover"}
web = TestClient(api.app, base_url="http://localhost")
calls = []


def answer_with(reply, stop="end_turn"):
    def create(**request):
        calls.append(request)
        if isinstance(reply, Exception):
            raise reply
        text = reply if isinstance(reply, str) else json.dumps(reply)
        return Obj(stop_reason=stop, content=[Obj(type="text", text=text)])
    client = Obj(beta=Obj(messages=Obj(create=create)))
    client.with_options = lambda **options: client
    api.make_client = lambda: client


def send(path, name=None, **headers):
    calls.clear()
    reply = web.post("/read-clip", files={"clip": (name or path.name, path.read_bytes())}, headers=headers)
    assert not list(temp.iterdir()), "clip or frames left on disk"
    return reply


def failed(reply, status, words, asked_ai=False):
    assert reply.status_code == status and words in reply.json()["detail"], (reply.status_code, reply.text)
    assert bool(calls) == asked_ai, "the AI should only be asked about good clips"


def video(name, seconds, *codec):
    path = folder / name
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"testsrc=s=320x180:r=15:d={seconds}",
                    *(codec or ("-pix_fmt", "yuv420p")), str(path)], check=True)
    return path


with tempfile.TemporaryDirectory() as made:
    folder = Path(made)
    temp = folder / "temp"
    temp.mkdir()
    good = video("good.mp4", 12)
    tempfile.tempdir = str(temp)  # every temporary file of the request lands here

    # A good clip: 8 frames sent, 74 slots back, only the readable ones known.
    answer_with(FULL)
    reply = send(good)
    body = reply.json()
    assert reply.status_code == 200, reply.text
    images = [part for part in calls[0]["messages"][0]["content"] if part["type"] == "image"]
    assert len(images) == 8 and len(calls) == 1
    assert (body["known"], body["total"]) == (6, 74), (body["known"], body["total"])
    assert body["player_action"] == "peeked or left cover" and body["record"]["teammates"][0]["agent"] == "Sova"
    assert len(body["record"]["teammates"]) == 4 and len(body["record"]["enemies"]) == 5

    # "unknown" is allowed everywhere, and the other formats and short clips work.
    answer_with(BLANK)
    for path in (video("short.mov", 3), video("clip.webm", 11, "-c:v", "libvpx", "-deadline", "realtime")):
        reply = send(path)
        assert reply.status_code == 200 and reply.json()["known"] == 0, reply.text
        assert sum(part["type"] == "image" for part in calls[0]["messages"][0]["content"]) == 8

    # Bad uploads never reach the AI.
    failed(send(good, "clip.avi"), 415, "mp4, mov and webm")
    failed(send(video("long.mp4", 32)), 422, "limit is 30")
    junk = folder / "junk.mp4"
    junk.write_bytes(b"not a video")
    failed(send(junk), 422, "can't be read")
    playlist = folder / "sneaky.mp4"
    playlist.write_text(f"#EXTM3U\n#EXTINF:5,\n{good}\n#EXT-X-ENDLIST\n")
    failed(send(playlist), 422, "can't be read")
    big = folder / "big.mp4"
    big.write_bytes(b"0" * (api.MAX_BYTES + 1))
    failed(send(big), 413, "50 MB")
    big.write_bytes(b"0" * (api.MAX_BYTES + 20_000))
    failed(send(big), 413, "50 MB")
    failed(send(good, **{"Sec-Fetch-Site": "cross-site"}), 403, "other websites")
    assert web.post("/read-clip").status_code in (411, 422)
    assert web.get("/docs", headers={"Host": "evil.example"}).status_code == 400

    # Answers that don't fit the form are errors, never passed on.
    for bad in (FULL | {"map": "Dust 2"}, FULL | {"extra": "x"}, FULL | {"enemies": [FOE] * 6},
                FULL | {"score": "x" * 81}, {"map": "Haven"}, "not json"):
        answer_with(bad)
        failed(send(good), 502, "didn't fit", asked_ai=True)
    for stop in ("refusal", "max_tokens", "schema_enforcement_failed"):
        answer_with(FULL, stop)
        failed(send(good), 502, "didn't fit", asked_ai=True)

    # AI service problems.
    request = httpx.Request("POST", "https://fake.test")
    def status(kind, code):
        return kind("fake", response=httpx.Response(code, request=request), body=None)
    for error, code, words in (
            (status(anthropic.AuthenticationError, 401), 503, "Not signed in"),
            (TypeError("no key"), 503, "Not signed in"),
            (status(anthropic.RateLimitError, 429), 503, "Too many"),
            (status(anthropic.InternalServerError, 500), 502, "failed"),
            (anthropic.APIConnectionError(request=request), 502, "failed"),
            (anthropic.APITimeoutError(request=request), 504, "too long")):
        answer_with(error)
        failed(send(good), code, words, asked_ai=True)
    tempfile.tempdir = None

# The API rejects these keywords, and needs every property required.
text = json.dumps(ai_schema())
assert not any(word in text for word in ("maxItems", "maxLength", "minLength", "oneOf", '"default"'))
for part in (ai_schema(), *ai_schema()["$defs"].values()):
    assert part["additionalProperties"] is False and set(part["required"]) == set(part["properties"])
print("ok")
