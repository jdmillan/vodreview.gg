"""Write web/demo.json (the ready-made deaths), web/mistakes.json and web/rounds.json (for the home page).

Run: python3 scripts/build_demo.py   (again after changing pro_rounds.csv or a reason)
Then open http://localhost:8431/review.html?demo

These are other players' public streams, embedded and never downloaded. A person
filled in each situation, not the AI, and the page says so.
"""
import json
import re

from match_round import DATA, MISTAKES, load, reason
from serve import WEB, result

LINK = {"map": "Haven", "agent": "Skye", "spike": "C", "side": "defending", "location": "link",
        "allies_alive": "4", "enemies_alive": "5", "time_left": "over 30 seconds",
        "what_player_did": "pushed without a teammate close enough to trade"}
# death and before are seconds: when they die in the video, and how long before that the decision is.
# pro is who must show up, so a data change can't quietly break the demo.
DEATHS = [
    {"title": "Ran out of link alone", "shows": "A pro from the same spot",
     "youtube": "A6rh9X2u__E", "death": 3423, "before": 11, "form": LINK, "pro": "zekken"},
    {"title": "Flew into the open", "shows": "No pro round yet",
     "youtube": "JgKf5tIG-OA", "death": 5249, "before": 4, "pro": None,
     "form": LINK | {"agent": "Jett", "location": "garage", "allies_alive": "3", "enemies_alive": "2",
                     "time_left": "15 to 30 seconds", "what_player_did": "moved into the open against several enemies"}},
]


def build(rounds):
    demo = []
    for death in DEATHS:
        answer = result(death["form"], rounds)
        found = answer["pros"][0]["name"] if answer["pros"] else None
        assert found == death["pro"], f"{death['title']}: expected {death['pro']}, got {found}"
        demo.append({name: death[name] for name in ("title", "shows", "youtube", "death", "before")} | {"answer": answer})
    return demo


def unnamed(text, name):
    """The landing page never names a pro: 'zekken used' becomes 'The pro used', and 'so zekken' becomes 'so the pro'."""
    text = re.sub(rf"(^|[.!?] ){re.escape(name)}\b", r"\1The pro", text)
    return re.sub(rf"\b{re.escape(name)}\b", "the pro", text)


def place(row):
    """The game's own name for the spot, like 'C Link', so the home page can find it on the map."""
    spot = "site" if row["location"] == "on site" else row["location"].removeprefix(f"{row['site']} ")
    return f"{row['site']} {spot.title()}"


def public(row):
    """One pro round for the landing page, without the name or JD's notes."""
    return {"map": row["map"], "place": place(row), "agent": row["agent"], "source": row["source"],
            "players": f"{row['allies_alive']}v{row['enemies_alive']}", "why": unnamed(row["pro_reason"], row["pro_name"]),
            "youtube": row["video_url"].split("v=")[1], "start": int(row["timestamp_seconds"]), "end": int(row["end_seconds"])}


if __name__ == "__main__":
    rounds = load(DATA / "pro_rounds.csv")
    demo = build(rounds)
    public_rounds = [public(row) for row in rounds]
    assert not any(row["pro_name"] in json.dumps(public_rounds) for row in rounds), "a pro's name is on the landing page"
    (WEB / "rounds.json").write_text(json.dumps(public_rounds, indent=1) + "\n", encoding="utf-8")
    (WEB / "demo.json").write_text(json.dumps(demo, indent=1) + "\n", encoding="utf-8")
    # Only mistakes with an approved reason in docs/spec.md.
    mistakes = [{"name": name, "reason": reason(action)} for action, name in MISTAKES.items()]
    mistakes = [item for item in mistakes if not item["reason"].startswith("(")]
    (WEB / "mistakes.json").write_text(json.dumps(mistakes, indent=1) + "\n", encoding="utf-8")
    print(f"{len(demo)} deaths written to web/demo.json, {len(mistakes)} mistakes to web/mistakes.json")
