from fastapi import APIRouter, Depends

from ..db.auth import get_current_user_id
from ..db.supabase_client import get_supabase

router = APIRouter(prefix="/achievements", tags=["achievements"])


@router.get("")
async def list_achievements(user_id: str = Depends(get_current_user_id)):
    supabase = get_supabase()
    catalog = supabase.table("achievements").select("*").execute().data
    unlocked = supabase.table("user_achievements").select("achievement_id").eq("user_id", user_id).execute().data
    unlocked_ids = {row["achievement_id"] for row in unlocked}
    return [
        {**a, "unlocked": a["id"] in unlocked_ids}
        for a in catalog
    ]


def check_and_unlock_achievements(user_id: str, streaks: dict, totals: dict) -> list[str]:
    """Call this after a log submission (wired into routers/logs.py) to check
    simple threshold-based achievements and unlock any newly earned ones.
    `totals` should contain cumulative sums like study_hours_total, steps_total, etc.
    Returns list of newly unlocked achievement codes."""
    supabase = get_supabase()
    newly_unlocked = []

    checks = {
        "water_7_day": streaks.get("water_streak", 0) >= 7,
        "study_100_hours": totals.get("study_hours_total", 0) >= 100,
        "sleep_10_before_11": streaks.get("sleep_streak", 0) >= 10,
        "steps_100000": totals.get("steps_total", 0) >= 100000,
        "reading_10_books": totals.get("reading_minutes_total", 0) >= 10 * 300,  # ~5hrs/book estimate
        "logs_365": totals.get("logs_count", 0) >= 365,
    }

    for code, met in checks.items():
        if not met:
            continue
        achievement = supabase.table("achievements").select("id").eq("code", code).maybe_single().execute().data
        if not achievement:
            continue
        already = (
            supabase.table("user_achievements")
            .select("id").eq("user_id", user_id).eq("achievement_id", achievement["id"])
            .execute().data
        )
        if not already:
            supabase.table("user_achievements").insert(
                {"user_id": user_id, "achievement_id": achievement["id"]}
            ).execute()
            newly_unlocked.append(code)

    return newly_unlocked
