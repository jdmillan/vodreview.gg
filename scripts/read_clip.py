"""Fill in the situation form for death clips, and ask only about unsure fields.

Run: .venv/bin/python scripts/read_clip.py clips/death1.mp4 clips/death2.mp4

Each clip must be your own recording and end at the death. Its last seconds are
sent to the Claude API as still images. Claude reads the clip twice. A field is
kept only if both reads agree; otherwise you are asked. The form is saved in
data/clip_forms.csv, then the closest pro round is shown.
"""
import argparse
import base64
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from match_round import describe, load

ROOT = Path(__file__).resolve().parent.parent
MODEL = "claude-opus-5-6"
SECONDS, FPS = 15, 2  # the real mistake can be 10+ seconds before the death
READS = 2

# None means free text. "unsure" is added to every list.
FIELDS = {
    "map": ["Abyss", "Ascent", "Bind", "Breeze", "Corrode", "Fracture", "Haven", "Icebox", "Lotus", "Pearl", "Split", "Summit", "Sunset"],
    "agent": None,
    "spike": ["A", "B", "C", "not planted"],
    "side": ["attacking", "defending"],
    "location": ["link", "garage", "C long", "on site", "other"],
    "allies_alive": list("12345"),
    "enemies_alive": list("012345"),
    "time_left": ["over 30 seconds", "15 to 30 seconds", "under 15 seconds"],
    "what_player_did": [
        "peeked or left cover", "pushed without a teammate close enough to trade",
        "repeeked a known angle", "stayed after being seen",
        "went in with util unused", "went in before the team was ready",
        "moved into the open against several enemies", "other"],
}
COLUMNS = ["clip", *FIELDS, "asked", "still_unsure"]
SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": list(FIELDS),
    "properties": {
        name: {"type": "string", "enum": [*options, "unsure"]} if options else {"type": "string"}
        for name, options in FIELDS.items()},
}
PROMPT = f"""These are frames from the end of one Valorant clip, in order, {FPS} per second. \
The clip ends when the player recording it dies. Fill in the form.

- agent: the player's own agent, not one they spectate after dying.
- allies_alive (counting the player), enemies_alive and time_left: about 5 seconds before the death. \
time_left is the round timer, or time until the spike explodes if it is planted.
- location: where the player was when they made that last choice, not where they died. The game \
shows a place name above the minimap, even when a webcam covers the map. At the exit from link it \
switches between "C Link" and "C Site"; answer "link" there. The named places are Haven's C side; \
answer "other" for anywhere else.
- what_player_did: the player's last real choice before dying. Pick what the frames show. \
Do not judge whether it was a mistake.

Some frames have enlarged copies of the top bar and the place name underneath. The top bar shows \
the agents still alive: the player's team on the left, enemies on the right.

Answer "unsure" for anything the frames do not clearly show. "unsure" is always better than a guess."""


# The review page also asks for advice. It must follow the core rule in docs/rules.md.
ADVICE = ("you_knew", "better_choice", "round_effect")
ADVICE_SCHEMA = SCHEMA | {
    "required": [*FIELDS, *ADVICE],
    "properties": SCHEMA["properties"] | {name: {"type": "string"} for name in ADVICE},
}
ADVICE_PROMPT = PROMPT + """

Then help the player decide better next time. Judge the choice in what_player_did using only what \
the player could see or work out at the moment they made it: the minimap, killfeed, top bar, spike, \
timer, their util, and ordinary game sense about those facts. The later frames show how it ended. \
Never use anything from them that the player could not have known, such as where a hidden enemy was.

- you_knew: the facts on screen that mattered for this choice. Say what was shown, never that the \
player ignored it.
- better_choice: one thing this player could have done instead with that information, their agent and \
their util, and why. If nothing was clearly better, say the choice was fine.
- round_effect: what the death changed for their team, from the players alive, spike and time shown. \
Do not say how the round ended.

Write each as one or two short, plain sentences to "you". Do not mention frames or images, name a \
pro, give percentages, or say a choice would have won the fight or the round. Answer "unsure" \
for any the frames do not support."""


def get_frames(clip, seconds=SECONDS, fps=FPS, input_format=()):
    """Return JPEG bytes for the last part of the clip."""
    if not Path(clip).is_file():
        raise ValueError(f"{clip}: not a file on this computer")
    with tempfile.TemporaryDirectory() as folder:
        result = subprocess.run(
            ["ffmpeg", "-nostdin", "-v", "error", *input_format, "-sseof", f"-{seconds}", "-i", str(Path(clip).resolve()),
             "-map", "0:v:0", "-vf", f"fps={fps},scale=-2:'min(720,ih)'", "-q:v", "3", "%04d.jpg"],
            cwd=folder, capture_output=True, text=True)
        frames = [path.read_bytes() for path in sorted(Path(folder).glob("*.jpg"))]
    if result.returncode or not frames:
        raise ValueError(f"{clip}: ffmpeg failed: {result.stderr.strip() or 'no frames'}")
    return frames


def read_once(client, frames, schema=SCHEMA, prompt=PROMPT):
    images = [{"type": "image", "source": {"type": "base64", "media_type": "image/jpeg",
                                           "data": base64.standard_b64encode(frame).decode()}}
              for frame in frames]
    response = client.beta.messages.create(
        model=MODEL,
        max_tokens=16000,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",  # another Claude model answers if this one declines
        cache_control={"type": "ephemeral"},  # makes the second read cheaper
        output_config={"effort": "medium", "format": {"type": "json_schema", "schema": schema}},
        messages=[{"role": "user", "content": [*images, {"type": "text", "text": prompt}]}],
    )
    if response.stop_reason != "end_turn":
        raise ValueError(f"no usable answer ({response.stop_reason})")
    return json.loads(next(block.text for block in response.content if block.type == "text"))


def merge(reads):
    """Keep fields where every read agrees and none is unsure. Return (form, unsure fields)."""
    form, unsure = {}, []
    for name in FIELDS:
        answers = {read[name].strip().lower() for read in reads}
        if len(answers) == 1 and not answers & {"", "unsure"}:
            form[name] = reads[0][name].strip()
        else:
            form[name] = ""
            unsure.append(name)
    return form, unsure


def advice(reads, form):
    """Return the first read's advice, or blanks if the reads disagree on the choice it is about."""
    kept = {name: "" if reads[0][name].strip().lower().rstrip(".") == "unsure" else reads[0][name].strip() for name in ADVICE}
    if not form["what_player_did"]:
        return dict.fromkeys(ADVICE, "")
    if not (form["allies_alive"] and form["enemies_alive"]):
        kept["round_effect"] = ""  # it would rest on player counts the reads disagree on
    return kept


def ask(name, reads):
    """Ask a person for one field. Blank means still unknown."""
    options = FIELDS[name]
    print(f"\n{name}? Claude read: {' / '.join(read[name] for read in reads)}")
    for number, option in enumerate(options or [], 1):
        print(f"  {number}. {option}")
    while True:
        answer = input("Number, or Enter if you don't know: " if options else "Type it, or Enter to skip: ").strip()
        if not answer or not options:
            return answer
        if answer.isascii() and answer.isdigit() and 1 <= int(answer) <= len(options):
            return options[int(answer) - 1]
        print("Not one of the numbers.")


def process(client, clip, ask_person=ask):
    frames = get_frames(clip)
    reads = [read_once(client, frames) for _ in range(READS)]
    form, unsure = merge(reads)
    if ask_person:
        for name in unsure:
            form[name] = ask_person(name, reads)
    return {"clip": Path(clip).name, **form, "asked": " ".join(unsure),
            "still_unsure": " ".join(name for name in unsure if not form[name])}


def save(row, path):
    new = not path.exists()
    with open(path, "a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, COLUMNS, lineterminator="\n")
        if new:
            writer.writeheader()
        writer.writerow(row)


def load_env(path):
    if path.is_file():
        for line in path.read_text().splitlines():
            name, sign, value = line.partition("=")
            if sign and not name.strip().startswith("#") and value.strip():
                os.environ.setdefault(name.strip(), value.strip().strip("'\""))


def main():
    parser = argparse.ArgumentParser(description="Fill in the situation form for your own death clips.")
    parser.add_argument("clips", nargs="+")
    parser.add_argument("--out", type=Path, default=ROOT / "data" / "clip_forms.csv")
    args = parser.parse_args()
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg not found. Install it with: brew install ffmpeg")
    import anthropic  # here so the test runs without it
    load_env(ROOT / ".env")
    client = anthropic.Anthropic()
    failed = False
    for clip in args.clips:
        print(f"\n== {clip}")
        try:
            row = process(client, clip, ask if sys.stdin.isatty() else None)
        except (anthropic.AuthenticationError, TypeError) as error:
            # The SDK raises TypeError when it finds no key or sign-in at all.
            sys.exit(f"Not signed in to the Claude API: {error}")
        except anthropic.RateLimitError:
            sys.exit("Claude API rate limit reached. Wait a bit and run the remaining clips again.")
        except anthropic.APIStatusError as error:
            sys.exit(f"Claude API error {error.status_code}: {error.message}")
        except anthropic.APIConnectionError as error:
            sys.exit(f"Could not reach the Claude API: {error}")
        except ValueError as error:
            failed = True
            print(f"ERROR {error}", file=sys.stderr)
            continue
        save(row, args.out)
        for name in COLUMNS[1:]:
            print(f"{name}: {row[name] or '-'}")
        print(f"\n{describe(row, load(ROOT / 'data' / 'pro_rounds.csv'))}")
    sys.exit(failed)


if __name__ == "__main__":
    main()
