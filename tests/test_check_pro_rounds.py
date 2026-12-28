"""Run: PYTHONPATH=scripts .venv/bin/python tests/test_check_pro_rounds.py   (all rows here are FAKE)"""
import csv
import tempfile
from pathlib import Path

from check_pro_rounds import COLUMNS, check, video_key

FAKE = dict.fromkeys(COLUMNS, "FAKE") | {
    "video_url": "https://www.youtube.com/watch?v=FAKEFAKE001",
    "timestamp_seconds": "100", "end_seconds": "130", "source": "ranked",
    "map": "Haven", "site": "C", "location": "link", "works_solo_queue": "yes", "needs_aim": "no",
    "allies_alive": "2", "enemies_alive": "3",
    "grouped": "yes", "tradeable": "yes", "split": "no", "util_used": "no",
    "enough_time": "yes", "round_result": "won",
}


def run(*changes):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "fake.csv"
        with open(path, "w", newline="") as file:
            writer = csv.DictWriter(file, COLUMNS)
            writer.writeheader()
            writer.writerows(FAKE | change for change in changes)
        return check(path, online=False)


assert run() == (0, [], [])
assert run({}) == (1, [], [])
assert "missing decision" in run({"decision": " "})[1][0]
assert run({"agent": ""})[1:] == ([], ["line 2: agent is blank"])
assert run({"pro_reason": "", "notes": ""}) == (1, [], [])
assert "whole number" in run({"timestamp_seconds": "1:40"})[1][0]
assert "end_seconds must be" in run({"end_seconds": "100"})[1][0]
assert run({"end_seconds": ""})[1:] == ([], ["line 2: end_seconds is blank"])
assert "source must be" in run({"source": "scrim"})[1][0]
assert "map must be" in run({"map": "Bind"})[1][0]
assert "site must be" in run({"site": "A"})[1][0]
assert "location must be" in run({"location": "Link"})[1][0]
assert "allies_alive must be" in run({"allies_alive": "0"})[1][0]
assert "needs_aim must be" in run({"needs_aim": "maybe"})[1][0]
assert "split must be" in run({"split": "maybe"})[1][0]
assert "round_result must be" in run({"round_result": "yes"})[1][0]
assert run({"tradeable": ""})[1:] == ([], ["line 2: tradeable is blank"])
assert "not a full" in run({"video_url": "https://example.com/x"})[1][0]
# Same video written two ways is still a duplicate.
assert "duplicate of line 2" in run({}, {"video_url": "https://youtu.be/FAKEFAKE001?t=5"})[1][0]
assert "may be the same" in run({}, {"timestamp_seconds": "120"})[2][0]
assert run({}, {"timestamp_seconds": "500", "end_seconds": "530"}) == (2, [], [])
assert video_key("https://www.twitch.tv/videos/123") == ("twitch", "123")
assert video_key("https://www.youtube.com/shorts/FAKEFAKE001") is None
print("ok")
