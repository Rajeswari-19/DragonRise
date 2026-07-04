"""
Dragon evolution: maps accumulated XP (and a minimum attribute floor) to a
life stage. Evolution requires both enough XP AND that the dragon hasn't been
badly neglected -- a dragon with high XP but very low health/happiness holds
at its current stage until the user brings it back up, which is what creates
real stakes instead of a pure XP treadmill.
"""

from dataclasses import dataclass

STAGES = [
    {"name": "egg", "min_xp": 0, "min_avg_attr": 0},
    {"name": "baby", "min_xp": 50, "min_avg_attr": 25},
    {"name": "teen", "min_xp": 250, "min_avg_attr": 35},
    {"name": "adult", "min_xp": 800, "min_avg_attr": 45},
    {"name": "ancient", "min_xp": 2000, "min_avg_attr": 55},
    {"name": "legendary", "min_xp": 4500, "min_avg_attr": 65},
    {"name": "celestial", "min_xp": 9000, "min_avg_attr": 75},
]


@dataclass
class EvolutionResult:
    stage: str
    stage_index: int
    evolved: bool          # did the dragon just level up this call?
    next_stage: str | None
    xp_to_next: int | None


def average_attributes(attrs: dict) -> float:
    keys = ["health", "energy", "strength", "stamina", "intelligence",
            "discipline", "magic", "happiness", "friendship", "confidence"]
    values = [attrs[k] for k in keys if k in attrs]
    return sum(values) / len(values) if values else 0


def resolve_stage(xp: int, attrs: dict, previous_stage: str) -> EvolutionResult:
    avg_attr = average_attributes(attrs)

    eligible_index = 0
    for i, s in enumerate(STAGES):
        if xp >= s["min_xp"] and avg_attr >= s["min_avg_attr"]:
            eligible_index = i

    new_stage = STAGES[eligible_index]["name"]
    previous_index = next((i for i, s in enumerate(STAGES) if s["name"] == previous_stage), 0)
    evolved = eligible_index > previous_index

    next_stage = STAGES[eligible_index + 1]["name"] if eligible_index + 1 < len(STAGES) else None
    xp_to_next = (STAGES[eligible_index + 1]["min_xp"] - xp) if next_stage else None

    return EvolutionResult(
        stage=new_stage,
        stage_index=eligible_index,
        evolved=evolved,
        next_stage=next_stage,
        xp_to_next=max(0, xp_to_next) if xp_to_next is not None else None,
    )
