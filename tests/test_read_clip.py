"""Run: PYTHONPATH=scripts .venv/bin/python tests/test_read_clip.py   (FAKE video and FAKE Claude answers, no API cost)"""
import csv
import json
import subprocess
import tempfile
from pathlib import Path
from types import SimpleNamespace as Obj

from read_clip import FPS, SECONDS, get_frames, process, save

FAKE = {"map": "Haven", "agent": "Clove", "spike": "C", "side": "defending", "location": "link", "allies_alive": "2",
        "enemies_alive": "3", "time_left": "15 to 30 seconds", "what_player_did": "peeked or left cover"}


def fake_client(*answers, stop="end_turn"):
    answers = iter(answers)
    calls = []

    def create(**request):
        calls.append(request)
        text = Obj(type="text", text=json.dumps(next(answers)))
        return Obj(stop_reason=stop, content=[Obj(type="thinking"), text])
    return Obj(beta=Obj(messages=Obj(create=create)), calls=calls)


def never(name, reads):
    raise AssertionError(f"asked about {name}")


with tempfile.TemporaryDirectory() as folder:
    clip = Path(folder) / "fake.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=s=640x360:r=30:d=20",
                    "-pix_fmt", "yuv420p", str(clip)], check=True)
    assert abs(len(get_frames(clip)) - SECONDS * FPS) <= 1

    # Both reads agree: fully automatic.
    client = fake_client(FAKE, FAKE | {"agent": "clove"})
    row = process(client, clip, never)
    assert row["agent"] == "Clove" and row["asked"] == "" and len(client.calls) == 2

    # A disagreement and an "unsure" (even in both reads) are asked, nothing else is.
    first = FAKE | {"time_left": "unsure"}
    second = first | {"enemies_alive": "4"}
    asked = []
    row = process(fake_client(first, second), clip, lambda name, reads: asked.append(name) or "")
    assert asked == ["enemies_alive", "time_left"], asked
    assert row["enemies_alive"] == "" and row["still_unsure"] == "enemies_alive time_left"
    row = process(fake_client(first, second), clip, lambda name, reads: "3")
    assert row["enemies_alive"] == "3" and row["still_unsure"] == ""

    out = Path(folder) / "forms.csv"
    save(row, out)
    save(row, out)
    assert len(list(csv.DictReader(open(out)))) == 2

    for bad in (lambda: process(fake_client(FAKE, stop="refusal"), clip), lambda: get_frames("nope.mp4")):
        try:
            bad()
        except ValueError:
            continue
        raise AssertionError("should have failed")
print("ok")
