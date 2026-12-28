"""Find the closest pro round for each form in data/clip_forms.csv.

Run: python3 scripts/match_round.py

Only rounds from the same map, site and exact spot count, and only for defenders.
Each team can be at most 1 player off. Then: closest player counts, then time left. Same agent only breaks ties. If nothing is close, there is no match.
"""
import csv
from pathlib import Path

from check_pro_rounds import REQUIRED, video_key

DATA = Path(__file__).resolve().parent.parent / "data"
MAX_PLAYER_GAP = 1  # most players either team can be off by. Raise it to match more loosely.
# What the form says the player did -> its row in the reason table in docs/spec.md.
MISTAKES = {
    "pushed without a teammate close enough to trade": "No trade",
    "repeeked a known angle": "Repeek",
    "went in with util unused": "Unused util",
    "went in before the team was ready": "Bad timing",
    "stayed after being seen": "Stayed after being seen",
    "moved into the open against several enemies": "Open to too many angles",
}
TIMES = ["under 15 seconds", "15 to 30 seconds", "over 30 seconds"]


def usable(row):
    """Only finished rounds worth showing as an example."""
    return (all(row[name] for name in REQUIRED)
            and row["allies_alive"].isdecimal() and row["enemies_alive"].isdecimal()
            and row["works_solo_queue"] != "no" and row["needs_aim"] != "yes"
            # A save loses the round but can still be the better choice.
            and (row["round_result"] == "won" or row["decision"] == "save"))


def time_gap(form_time, seconds):
    if form_time not in TIMES or not seconds.isdecimal():
        return len(TIMES)  # unknown ranks last
    bucket = 0 if int(seconds) < 15 else 1 if int(seconds) <= 30 else 2
    return abs(TIMES.index(form_time) - bucket)


def matches(form, rounds):
    """Return (the rounds tied for closest player counts, best first, None) or ([], why there is no match)."""
    if form["side"] != "defending":
        return [], "our pro rounds only cover retakes so far, and you weren't clearly defending"
    if form["spike"] not in ("A", "B", "C"):
        return [], "our pro rounds only cover retakes so far, and the spike wasn't clearly planted"
    if not form["location"]:
        return [], "the AI couldn't tell where you were, so there's no pro round to compare"
    if not (form["allies_alive"] and form["enemies_alive"]):
        return [], "the AI couldn't tell how many players were alive, so there's no pro round to compare"
    ranked = []
    for row in rounds:
        if not usable(row) or (row["map"], row["site"], row["location"]) != (
                form["map"], form["spike"], form["location"]):
            continue
        # Don't answer "you went alone" with a pro who also went alone.
        if MISTAKES.get(form["what_player_did"]) == "No trade" and row["decision"].startswith("solo"):
            continue
        gaps = [abs(int(row[name]) - int(form[name])) for name in ("allies_alive", "enemies_alive")]
        if max(gaps) <= MAX_PLAYER_GAP:
            other_agent = row["agent"].lower() != form["agent"].lower()
            ranked.append(((sum(gaps), time_gap(form["time_left"], row["time_left"]), other_agent), row))
    if not ranked:
        return [], "no pro round for this yet"
    ranked.sort(key=lambda pair: pair[0])
    return [row for rank, row in ranked if rank[0] == ranked[0][0][0]], None


def closest(form, rounds):
    """Return (round, None) or (None, why there is no match)."""
    rows, problem = matches(form, rounds)
    return (rows[0] if rows else None), problem


def link(row):
    site, video_id = video_key(row["video_url"])
    seconds = row["timestamp_seconds"]
    if site == "twitch":
        return f"https://www.twitch.tv/videos/{video_id}?t={seconds}s"
    return f"https://www.youtube.com/watch?v={video_id}&t={seconds}s"


def reason(action, spec=None):
    """Return the approved reason from docs/spec.md, or a note that there is none."""
    text = spec if spec is not None else (DATA.parent / "docs" / "spec.md").read_text(encoding="utf-8")
    mistake = MISTAKES.get(action)
    if not mistake:
        return "(no reason for this one)"
    for line in text.splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) == 2 and cells[0] == mistake and cells[1] != "(write this)":
            return cells[1]
    return "(not written yet)"


def describe(form, rounds):
    """The 3 part result as text. Reasons are only ever ones written by hand."""
    lines = [f"1. What you did: {form['what_player_did'] or 'unknown'}",
             f"2. Why it got you killed: {reason(form['what_player_did'])}"]
    row, problem = closest(form, rounds)
    if problem:
        return "\n".join([*lines, f"3. {problem}"])
    lines.append(f"3. From the same spot ({row['location']}), {row['pro_name']} ({row['agent'] or 'agent unknown'}) did this: {row['decision']}")
    lines.append(f"   You: {form['allies_alive']}v{form['enemies_alive']}. Pro: {row['allies_alive']}v{row['enemies_alive']}.")
    if row["agent"].lower() != form["agent"].lower():
        lines.append("   Different agent, so the pro may have used util you don't have.")
    lines.append(f"   Pro's reason: {row['pro_reason'] or '(not written yet)'}")
    lines.append(f"   {link(row)}")
    return "\n".join(lines)


def load(path):
    with open(path, newline="", encoding="utf-8-sig") as file:
        return [{name: (value or "").strip() for name, value in row.items() if name} for row in csv.DictReader(file)]


if __name__ == "__main__":
    forms = DATA / "clip_forms.csv"
    if not forms.exists():
        raise SystemExit("No forms yet. Run scripts/read_clip.py on a clip first.")
    pro_rounds = load(DATA / "pro_rounds.csv")
    for form in load(forms):
        print(f"\n== {form['clip']}\n{describe(form, pro_rounds)}")
