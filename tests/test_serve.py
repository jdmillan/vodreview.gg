"""Run: PYTHONPATH=scripts .venv/bin/python tests/test_serve.py   (the round here is FAKE)"""
import base64

import serve
from pathlib import Path
from read_clip import ADVICE, FIELDS
from serve import read_frames, result
from test_match_round import FORM, pro

good = result(FORM | {"what_player_did": "pushed without a teammate close enough to trade"}, [pro("FAKE pro", "2", "3")])
assert [good["pros"][0][name] for name in ("name", "start", "youtube")] == ["FAKE pro", 100, "FAKEFAKE001"]
# Only rounds tied for closest player counts come back, best time first.
several = result(FORM, [pro("late", "3", "3", time="5"), pro("on time", "2", "4"), pro("further", "3", "4")])
assert [row["name"] for row in several["pros"]] == ["on time", "late"]
assert f"| No trade | {good['reason']} |" in (Path(__file__).resolve().parent.parent / "docs" / "spec.md").read_text(encoding="utf-8")
# A pro from another spot never shows, even for the same mistake.
alone = FORM | {"location": "C long", "what_player_did": "pushed without a teammate close enough to trade"}
assert not result(alone, [pro("same mistake", "2", "3", mistake_it_answers="no trade")])["pros"]
# Junk from the browser becomes blank instead of crashing.
junk = result({"allies_alive": "<b>", "enemies_alive": None, "side": "defending", "spike": "C"}, [])
assert not junk["pros"] and junk["problem"]
assert result({}, [])["problem"]
# Frames from the page: both reads must agree, and only JPEGs get through.
jpeg = base64.b64encode(b"\xff\xd8FAKE").decode()
TIPS = {name: f"FAKE {name}" for name in ADVICE}
FULL = FORM | TIPS
def fake_reads(*answers):
    answers = iter(answers)
    serve.read_once = lambda client, images, schema, prompt: next(answers)
    return read_frames(None, [jpeg])
assert fake_reads(FULL, FULL) == {name: FULL[name] for name in (*FIELDS, *ADVICE)}
assert result(FULL, [])["advice"] == TIPS and result({}, [])["advice"] == dict.fromkeys(ADVICE, "")
# Advice goes away when the reads disagree on what it is about.
split = fake_reads(FULL, FULL | {"enemies_alive": "unsure"})
assert split["enemies_alive"] == split["round_effect"] == "" and split["better_choice"]
split = fake_reads(FULL, FULL | {"what_player_did": "repeeked a known angle"})
assert not any(split[name] for name in ADVICE)
assert fake_reads(FULL | {"you_knew": "Unsure."}, FULL)["you_knew"] == ""
for bad in (None, [], [jpeg] * 41, ["not base64!"], [base64.b64encode(b"GIF89a").decode()]):
    try:
        read_frames(None, bad)
    except ValueError:
        continue
    raise AssertionError(bad)
print("ok")
