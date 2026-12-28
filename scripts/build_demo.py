"""Write web/demo.json (the ready-made deaths) and web/mistakes.json (the landing page list).

Run: python3 scripts/build_demo.py   (again after changing pro_rounds.csv or a reason)
Then open http://localhost:8431/review.html?demo

These are other players' public streams, embedded and never downloaded. A person
filled in each situation, not the AI, and the page says so.
"""
import json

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


if __name__ == "__main__":
    demo = build(load(DATA / "pro_rounds.csv"))
    (WEB / "demo.json").write_text(json.dumps(demo, indent=1) + "\n", encoding="utf-8")
    # Only mistakes with an approved reason in docs/spec.md.
    mistakes = [{"name": name, "reason": reason(action)} for action, name in MISTAKES.items()]
    mistakes = [item for item in mistakes if not item["reason"].startswith("(")]
    (WEB / "mistakes.json").write_text(json.dumps(mistakes, indent=1) + "\n", encoding="utf-8")
    print(f"{len(demo)} deaths written to web/demo.json, {len(mistakes)} mistakes to web/mistakes.json")
