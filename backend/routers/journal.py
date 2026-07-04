from datetime import date
from fastapi import APIRouter, Depends

from ..db.auth import get_current_user_id
from ..db.supabase_client import get_supabase
from ..services import ai_companion

router = APIRouter(prefix="/journal", tags=["journal"])


@router.get("")
async def list_journal(user_id: str = Depends(get_current_user_id), limit: int = 30):
    supabase = get_supabase()
    resp = (
        supabase.table("journal_entries")
        .select("*")
        .eq("user_id", user_id)
        .order("log_date", desc=True)
        .limit(limit)
        .execute()
    )
    return resp.data


@router.post("/generate-today")
async def generate_today_entry(user_id: str = Depends(get_current_user_id)):
    """Call this once per day (e.g. via a cron / scheduled Supabase function,
    or right after the daily log is submitted) to write today's journal entry."""
    supabase = get_supabase()
    today = date.today().isoformat()

    dragon = supabase.table("dragons").select("*").eq("user_id", user_id).single().execute().data
    streak = supabase.table("streaks").select("*").eq("user_id", user_id).maybe_single().execute().data or {}

    content = await ai_companion.generate_journal_entry({
        "dragon_name": dragon["name"],
        "stage": dragon["stage"],
        "overall_streak": streak.get("overall_streak", 0),
        "todays_summary": "see daily_logs",
        "yesterdays_summary": "see history",
        "recent_achievements": None,
        "friendship_memory": None,
        "health": dragon["health"],
        "energy": dragon["energy"],
        "happiness": dragon["happiness"],
    })

    supabase.table("journal_entries").upsert({
        "user_id": user_id, "log_date": today, "content": content,
    }).execute()
    return {"content": content}
