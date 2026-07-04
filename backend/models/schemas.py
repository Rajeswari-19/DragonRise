from pydantic import BaseModel
from datetime import date, time
from typing import Optional


class DailyLogIn(BaseModel):
    water_glasses: int = 0
    steps: int = 0
    sleep_hours: float = 0
    sleep_time: Optional[time] = None
    wake_time: Optional[time] = None
    screen_time_hours: float = 0
    medication_taken: bool = False
    study_hours: float = 0
    distracted_hours: float = 0
    coding_hours: float = 0
    reading_minutes: int = 0
    healthy_meals: int = 0
    junk_food_servings: int = 0
    mood: Optional[str] = None
    notes: Optional[str] = None


class DragonOut(BaseModel):
    name: str
    stage: str
    xp: int
    health: float
    energy: float
    strength: float
    stamina: float
    intelligence: float
    discipline: float
    magic: float
    happiness: float
    friendship: float
    confidence: float


class LogSubmitResponse(BaseModel):
    dragon: DragonOut
    xp_gained: int
    evolved: bool
    companion_message: str
    unlocked_achievements: list[str] = []


class ChatMessageIn(BaseModel):
    message: str


class ChatMessageOut(BaseModel):
    reply: str
