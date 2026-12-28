"""Run: PYTHONPATH=scripts .venv/bin/python tests/test_match_round.py   (all rounds here are FAKE)"""
from check_pro_rounds import ALLOWED, COLUMNS
from match_round import MISTAKES, closest, describe, link, reason
from read_clip import FIELDS

FORM = {"map": "Haven", "agent": "Clove", "spike": "C", "side": "defending", "location": "link", "allies_alive": "2",
        "enemies_alive": "3", "time_left": "15 to 30 seconds", "what_player_did": "other"}


def pro(name, allies, enemies, time="20", agent="Sova", **changes):
    return dict.fromkeys(COLUMNS, "") | {
        "video_url": "https://www.youtube.com/watch?v=FAKEFAKE001", "timestamp_seconds": "100",
        "pro_name": name, "source": "ranked", "map": "Haven", "site": "C", "location": "link", "agent": agent,
        "allies_alive": allies, "enemies_alive": enemies, "time_left": time, "decision": "FAKE",
        "round_result": "won", "mistake_it_answers": "none"} | changes


def winner(*rounds, **form):
    row, _ = closest(FORM | form, rounds)
    return row and row["pro_name"]


# Player counts beat time, time beats agent, agent only breaks ties.
assert winner(pro("near", "2", "3", time="5"), pro("far", "3", "3", agent="Clove")) == "near"
assert winner(pro("late", "2", "3", time="5", agent="Clove"), pro("same time", "2", "3")) == "same time"
assert winner(pro("other", "2", "3"), pro("same agent", "2", "3", agent="clove")) == "same agent"
assert winner(pro("no time", "2", "3", time=""), pro("time", "2", "3", time="40")) == "time"

# The exact spot matters more than everything else.
assert winner(pro("garage", "2", "3", agent="Clove", location="garage"), pro("link", "3", "4")) == "link"
assert winner(pro("garage", "2", "3", location="garage")) is None
assert winner(pro("link", "2", "3"), location="") is None

# Nothing close, or not a usable example.
assert winner(pro("1 off each", "3", "4")) == "1 off each"
assert winner(pro("allies 2 off", "4", "3")) is None
assert winner(pro("enemies 2 off", "2", "5")) is None
assert winner() is None
for bad in ({"round_result": "lost"}, {"round_result": ""}, {"needs_aim": "yes"}, {"works_solo_queue": "no"},
            {"site": "A"}, {"decision": ""}, {"allies_alive": ""}):
    assert winner(pro("bad", "2", "3") | bad) is None, bad
assert winner(pro("saved", "2", "3", round_result="lost", decision="save")) == "saved"

# A pro who went alone is not the answer to a death from going alone.
solo = pro("solo", "2", "3", decision="solo FAKE")
assert winner(solo) == "solo"
assert winner(solo, what_player_did="pushed without a teammate close enough to trade") is None

# Not a retake, or not enough known.
good = pro("good", "2", "3")
for form in ({"side": "attacking"}, {"side": ""}, {"spike": "not planted"}, {"spike": ""},
             {"spike": "A"}, {"map": "other"}, {"enemies_alive": ""}):
    assert winner(good, **form) is None, form
assert winner(good, time_left="", agent="") == "good"

assert link(good) == "https://www.youtube.com/watch?v=FAKEFAKE001&t=100s"
assert link(good | {"video_url": "https://www.twitch.tv/videos/123"}) == "https://www.twitch.tv/videos/123?t=100s"
text = describe(FORM, [good])
assert "Different agent" in text and "&t=100s" in text and "(not written yet)" in text
assert "no pro round for this yet" in describe(FORM, [])

# Reasons come only from the table in docs/spec.md.
readme = "| Mistake | Reason shown |\n|---|---|\n| No trade | FAKE reason. |\n| Repeek | (write this) |"
assert reason("pushed without a teammate close enough to trade", readme) == "FAKE reason."
assert reason("repeeked a known angle", readme) == "(not written yet)"
assert reason("other", readme) == reason("", readme) == "(no reason for this one)"
assert set(ALLOWED["location"]) == set(FIELDS["location"])  # or rounds silently never match
assert set(MISTAKES) <= set(FIELDS["what_player_did"])  # wording must match the form
print("ok")
