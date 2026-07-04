from fastapi import APIRouter, Depends, HTTPException

from ..models.schemas import DragonOut, ChatMessageIn, ChatMessageOut
from ..db.auth import get_current_user_id
from ..db.supabase_client import get_supabase
from ..services import ai_companion

router = APIRouter(prefix="/dragon", tags=["dragon"])

ATTR_FIELDS = [
    "health", "energy", "strength", "stamina", "intelligence",
    "discipline", "magic", "happiness", "friendship", "confidence",
]


@router.get("", response_model=DragonOut)
async def get_my_dragon(user_id: str = Depends(get_current_user_id)):
    supabase = get_supabase()
    resp = supabase.table("dragons").select("*").eq("user_id", user_id).maybe_single().execute()
    dragon = resp.data
    if not dragon:
        # first login: create the starting egg
        starter = {
            "user_id": user_id, "name": "Hatchling", "stage": "egg", "xp": 0,
            "health": 50, "energy": 50, "strength": 30, "stamina": 30,
            "intelligence": 30, "discipline": 30, "magic": 20,
            "happiness": 60, "friendship": 40, "confidence": 30,
        }
        supabase.table("dragons").insert(starter).execute()
        dragon = starter
    return DragonOut(name=dragon["name"], stage=dragon["stage"], xp=dragon["xp"],
                      **{f: dragon[f] for f in ATTR_FIELDS})


@router.post("/chat", response_model=ChatMessageOut)
async def chat_with_dragon(payload: ChatMessageIn, user_id: str = Depends(get_current_user_id)):
    supabase = get_supabase()
    dragon = supabase.table("dragons").select("*").eq("user_id", user_id).single().execute().data
    if not dragon:
        raise HTTPException(status_code=404, detail="Dragon not found")

    streak = supabase.table("streaks").select("*").eq("user_id", user_id).maybe_single().execute().data or {}

    reply = await ai_companion.generate_companion_message(
        context={
            "dragon_name": dragon["name"],
            "stage": dragon["stage"],
            "overall_streak": streak.get("overall_streak", 0),
            "todays_summary": "see today's log",
            "yesterdays_summary": "see history",
            "recent_achievements": None,
            "friendship_memory": None,
            "health": dragon["health"],
            "energy": dragon["energy"],
            "happiness": dragon["happiness"],
        },
        user_message=payload.message,
    )
    return ChatMessageOut(reply=reply)
