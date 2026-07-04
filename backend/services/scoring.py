"""
Scoring engine: converts a single day's habit log into dragon attribute deltas.

Design principle (per spec: "do not simply add points"):
Each habit is scored against a *target range*, not an absolute value, so a
day of "8 glasses of water" means something different for someone whose
healthy target is 6 vs 10. Deltas are then diminishing-returns capped so a
single extreme day can't fully compensate for a week of neglect, and stats
move toward the day's score rather than jumping directly to it -- this is
what gives the dragon a "trend", not a twitchy number.
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class DailyLog:
    water_glasses: int = 0
    steps: int = 0
    sleep_hours: float = 0.0
    screen_time_hours: float = 0.0
    study_hours: float = 0.0
    distracted_hours: float = 0.0
    coding_hours: float = 0.0
    reading_minutes: int = 0
    healthy_meals: int = 0
    junk_food_servings: int = 0
    mood: Optional[str] = None


@dataclass
class DragonAttributes:
    health: float = 50
    energy: float = 50
    strength: float = 30
    stamina: float = 30
    intelligence: float = 30
    discipline: float = 30
    magic: float = 20
    happiness: float = 60
    friendship: float = 40
    confidence: float = 30


# Reasonable daily targets used to normalize habit scores to a 0-1 scale.
TARGETS = {
    "water_glasses": 8,
    "steps": 8000,
    "sleep_hours": 8,
    "screen_time_hours_cap": 4,   # above this, energy starts dropping
    "study_hours": 3,
    "distracted_hours_cap": 2,    # above this, discipline starts dropping
    "healthy_meals": 3,
    "junk_food_cap": 1,           # above this, health starts dropping
}

MOVE_RATE = 0.12  # how far attributes move toward the day's target score (12% per day)
DAILY_DRIFT = 0.6  # small passive decay applied to every attribute each day (keeps stakes real)


def _normalize(value: float, target: float, cap_bonus: float = 1.3) -> float:
    """Map a raw habit value to a 0..1 score against its target, with a small
    bonus allowance for exceeding target, but capped so overdoing one habit
    can't be infinitely valuable."""
    if target <= 0:
        return 0.0
    ratio = value / target
    return max(0.0, min(ratio, cap_bonus)) / cap_bonus


def _move_toward(current: float, target_score_0_1: float, rate: float = MOVE_RATE) -> float:
    """Move `current` (0-100 scale) a fraction of the way toward the target
    score (expressed 0-1, scaled to 0-100), rather than snapping to it."""
    target_100 = target_score_0_1 * 100
    return current + (target_100 - current) * rate


def score_day(log: DailyLog, attrs: DragonAttributes) -> DragonAttributes:
    """Given today's log and the dragon's current attributes, return the
    dragon's new attributes after applying today's effects."""

    water_score = _normalize(log.water_glasses, TARGETS["water_glasses"])
    steps_score = _normalize(log.steps, TARGETS["steps"])
    sleep_score = _normalize(log.sleep_hours, TARGETS["sleep_hours"])
    study_score = _normalize(log.study_hours, TARGETS["study_hours"])
    meals_score = _normalize(log.healthy_meals, TARGETS["healthy_meals"])

    screen_penalty = max(0.0, log.screen_time_hours - TARGETS["screen_time_hours_cap"]) * 4
    distracted_penalty = max(0.0, log.distracted_hours - TARGETS["distracted_hours_cap"]) * 5
    junk_penalty = max(0.0, log.junk_food_servings - TARGETS["junk_food_cap"]) * 6

    reading_score = min(log.reading_minutes / 30, 1.3) / 1.3  # 30 min = full score
    coding_score = min(log.coding_hours / 2, 1.3) / 1.3        # 2 hrs = full score

    new = DragonAttributes(**vars(attrs))

    # ---- composite target scores per attribute (each habit can touch multiple) ----
    health_target = (water_score * 0.5 + meals_score * 0.5)
    energy_target = (water_score * 0.3 + sleep_score * 0.6 + (1 - min(screen_penalty, 1)) * 0.1)
    strength_target = (steps_score * 0.6 + meals_score * 0.4)
    stamina_target = (steps_score * 0.7 + sleep_score * 0.3)
    intelligence_target = (study_score * 0.6 + reading_score * 0.4)
    discipline_target = (study_score * 0.5 + (1 - min(distracted_penalty, 1)) * 0.5)
    magic_target = (study_score * 0.4 + coding_score * 0.4 + reading_score * 0.2)
    happiness_target = (sleep_score * 0.4 + meals_score * 0.2 + (1 if log.mood in ("great", "good") else 0.4) * 0.4)
    confidence_target = (steps_score * 0.3 + study_score * 0.3 + (1 if log.mood == "great" else 0.5) * 0.4)

    new.health = _move_toward(attrs.health, health_target) - junk_penalty - DAILY_DRIFT
    new.energy = _move_toward(attrs.energy, energy_target) - screen_penalty - DAILY_DRIFT
    new.strength = _move_toward(attrs.strength, strength_target) - DAILY_DRIFT
    new.stamina = _move_toward(attrs.stamina, stamina_target) - DAILY_DRIFT
    new.intelligence = _move_toward(attrs.intelligence, intelligence_target) - DAILY_DRIFT
    new.discipline = _move_toward(attrs.discipline, discipline_target) - distracted_penalty - DAILY_DRIFT
    new.magic = _move_toward(attrs.magic, magic_target) - DAILY_DRIFT
    new.happiness = _move_toward(attrs.happiness, happiness_target) - DAILY_DRIFT
    new.confidence = _move_toward(attrs.confidence, confidence_target) - DAILY_DRIFT
    # friendship grows slowly just from consistent engagement (handled by caller via streak bonus)

    # clamp all attributes to 0-100
    for field in vars(new):
        setattr(new, field, max(0.0, min(100.0, round(getattr(new, field), 1))))

    return new


def xp_gained_for_day(attrs_before: DragonAttributes, attrs_after: DragonAttributes) -> int:
    """XP is derived from *positive* attribute movement, not raw habit counts --
    so the dragon only grows when the user is actually trending better."""
    fields = vars(attrs_before).keys()
    gain = sum(max(0.0, getattr(attrs_after, f) - getattr(attrs_before, f)) for f in fields)
    return round(gain * 2)  # scale factor tuned so ~10-15 xp/day is typical
