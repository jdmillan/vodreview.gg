"""The 74 things we track about a round, plus the choice being judged.

ClipRead is what the AI is asked for. RoundRecord adds the things still images
can never show, always as "unknown", so every record has the same 74 slots.
"""
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

from read_clip import FIELDS

UNKNOWN = "unknown"
TEAMMATES, ENEMIES = 4, 5
Text = Annotated[str, Field(min_length=1, max_length=80)]
Map = Literal["Abyss", "Ascent", "Bind", "Breeze", "Corrode", "Fracture", "Haven", "Icebox", "Lotus", "Pearl",
              "Split", "Sunset", "other", "unknown"]
Action = Literal[(*FIELDS["what_player_did"], UNKNOWN)]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Teammate(Strict):
    location: Text
    agent: Text
    health: Text
    weapon: Text
    util_left: Text


class SeenEnemy(Strict):
    location: Text
    agent: Text
    weapon: Text


class Enemy(SeenEnemy):
    health: Text = UNKNOWN
    util_left: Text = UNKNOWN


class Shared(Strict):
    # Round
    map: Map
    side: Literal["attacking", "defending", "unknown"]
    spike_state: Literal["not planted", "planted A", "planted B", "planted C", "unknown"]
    spike_spot: Text
    time_left: Literal["over 30 seconds", "15 to 30 seconds", "under 15 seconds", "unknown"]
    score: Text
    # Players alive
    allies_alive: Literal["1", "2", "3", "4", "5", "unknown"]
    enemies_alive: Literal["0", "1", "2", "3", "4", "5", "unknown"]
    # The player
    location: Text
    agent: Text
    health: Text
    armor: Text
    weapon: Text
    util_left: Text
    ultimate_ready: Literal["yes", "no", "unknown"]
    aim_direction: Text
    # What the player could know
    enemies_seen: Literal["0", "1", "2", "3", "4", "5", "unknown"]
    enemy_knows_position: Literal["yes", "no", "unknown"]
    # Util in play and open angles
    allied_util_active: Text
    enemy_util_active: Text
    angles_exposed: Literal["one", "several", "unknown"]
    # Timing
    last_contact: Literal["under 3 seconds ago", "3 to 10 seconds ago", "over 10 seconds ago", "unknown"]
    nearest_teammate: Literal["close enough to trade", "too far to trade", "none alive", "unknown"]


class ClipRead(Shared):
    teammates: list[Teammate] = Field(max_length=TEAMMATES)
    enemies: list[SeenEnemy] = Field(max_length=ENEMIES)
    player_action: Action


class RoundRecord(Shared):
    teammates: list[Teammate]
    enemies: list[Enemy]
    # Still images can't show these. They wait for sound, VODs or match data.
    noise_made: Text = UNKNOWN
    sounds_heard: Text = UNKNOWN
    comms: Text = UNKNOWN
    own_aim_skill: Text = UNKNOWN
    enemy_aim_skill: Text = UNKNOWN
    own_habits: Text = UNKNOWN


class ClipResult(BaseModel):
    player_action: Action
    known: int
    total: int
    record: RoundRecord


def ai_schema():
    """The JSON shape the AI must answer in. Length limits are checked here instead, the API can't enforce them."""
    def clean(node):
        if isinstance(node, dict):
            return {key: clean(value) for key, value in node.items() if key not in ("maxItems", "maxLength", "minLength")}
        return [clean(item) for item in node] if isinstance(node, list) else node
    return clean(ClipRead.model_json_schema())


def slots(node):
    """Every single value in a record, as one flat list."""
    if isinstance(node, dict):
        node = list(node.values())
    return [value for item in node for value in slots(item)] if isinstance(node, list) else [node]


def to_result(answer):
    """Check the AI's answer and turn it into a full record. Raises ValueError if it doesn't fit."""
    read = ClipRead.model_validate(answer)
    data = read.model_dump()
    action = data.pop("player_action")
    blank = dict.fromkeys(Teammate.model_fields, UNKNOWN)
    data["teammates"] += [dict(blank) for _ in range(TEAMMATES - len(data["teammates"]))]
    data["enemies"] += [dict(blank) for _ in range(ENEMIES - len(data["enemies"]))]
    record = RoundRecord.model_validate(data)
    values = slots(record.model_dump())
    known = sum(value.strip().lower() != UNKNOWN for value in values)
    return ClipResult(player_action=action, known=known, total=len(values), record=record)
