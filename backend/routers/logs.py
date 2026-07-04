from datetime import date, timedelta
from fastapi import APIRouter, Depends, HTTPException

from ..models.schemas import DailyLogIn, LogSubmitResponse, DragonOut
from ..db.auth import get_current_user_id
from ..db.supabase_client import get_supabase
from ..services.scoring import DailyLog, DragonAttributes, score_day, xp_gained_for_day
from ..services.evolution import resolve_stage
from ..services import ai_companion

router = APIRouter(prefix="/logs", tags=["logs"])

ATTR_FIELDS = [
    "health", "energy", "strength", "stamina", "intelligence",
    "discipline", "magic", "happiness", "friendship", "confidence",
]


@router.post("", response_model=LogSubmitResponse)
async def submit_daily_log(payload: DailyLogIn, user_id: str = Depends(get_current_user_id)):
    supabase = get_supabase()
    today = date.today().isoformat()

    # 1. reject duplicate log for today (one log per day, per spec)
    existing = (
        supabase.table("daily_logs")
        .select("id")
        .eq("user_id", user_id)
        .eq("log_date", today)
        .execute()
    )
    if existing.data:
        raise HTTPException(status_code=409, detail="Today's log already submitted")

    # 2. store the raw log
    log_row = payload.model_dump()
    log_row.update({"user_id": user_id, "log_date": today})
    supabase.table("daily_logs").insert(log_row).execute()

    # 3. fetch current dragon
    dragon_resp = supabase.table("dragons").select("*").eq("user_id", user_id).single().execute()
    dragon = dragon_resp.data
    if not dragon:
        raise HTTPException(status_code=404, detail="Dragon not found for this user")

    attrs_before = DragonAttributes(**{f: dragon[f] for f in ATTR_FIELDS})
    day_log = DailyLog(
        water_glasses=payload.water_glasses,
        steps=payload.steps,
        sleep_hours=payload.sleep_hours,
        screen_time_hours=payload.screen_time_hours,
        study_hours=payload.study_hours,
        distracted_hours=payload.distracted_hours,
        coding_hours=payload.coding_hours,
        reading_minutes=payload.reading_minutes,
        healthy_meals=payload.healthy_meals,
        junk_food_servings=payload.junk_food_servings,
        mood=payload.mood,
    )

    # 4. run scoring engine
    attrs_after = score_day(day_log, attrs_before)
    xp_gained = xp_gained_for_day(attrs_before, attrs_after)
    new_xp = dragon["xp"] + xp_gained

    # 5. resolve evolution
    evo = resolve_stage(new_xp, vars(attrs_after), dragon["stage"])

    # 6. update streaks
    streak_resp = supabase.table("streaks").select("*").eq("user_id", user_id).maybe_single().execute()
    streak = streak_resp.data or {
        "user_id": user_id, "water_streak": 0, "sleep_streak": 0, "study_streak": 0,
        "healthy_food_streak": 0, "exercise_streak": 0, "overall_streak": 0,
        "longest_overall_streak": 0, "last_log_date": None,
    }
    yesterday = (date.today() - timedelta(days=1)).isoformat()
    consecutive = streak["last_log_date"] == yesterday
    bump = lambda cur, hit: (cur + 1) if hit and consecutive else (1 if hit else 0)

    streak["water_streak"] = bump(streak["water_streak"], payload.water_glasses >= 8)
    streak["sleep_streak"] = bump(streak["sleep_streak"], payload.sleep_hours >= 7)
    streak["study_streak"] = bump(streak["study_streak"], payload.study_hours >= 2)
    streak["healthy_food_streak"] = bump(streak["healthy_food_streak"], payload.junk_food_servings <= 1)
    streak["exercise_streak"] = bump(streak["exercise_streak"], payload.steps >= 6000)
    streak["overall_streak"] = (streak["overall_streak"] + 1) if consecutive else 1
    streak["longest_overall_streak"] = max(streak["longest_overall_streak"], streak["overall_streak"])
    streak["last_log_date"] = today
    supabase.table("streaks").upsert(streak).execute()

    # 7. persist updated dragon
    update_row = {**vars(attrs_after), "xp": new_xp, "stage": evo.stage, "updated_at": "now()"}
    supabase.table("dragons").update(update_row).eq("user_id", user_id).execute()

    # 8. stat history row (for weekly reports/charts)
    supabase.table("dragon_stats_history").upsert({
        "user_id": user_id, "log_date": today, **vars(attrs_after), "xp_gained": xp_gained,
    }).execute()

    # 9. build AI companion message (requires GEMINI_API_KEY set)
    try:
        message = await ai_companion.generate_companion_message({
            "dragon_name": dragon["name"],
            "stage": evo.stage,
            "overall_streak": streak["overall_streak"],
            "todays_summary": log_row,
            "yesterdays_summary": "see daily_logs for full history",
            "recent_achievements": None,
            "friendship_memory": None,
            "health": attrs_after.health,
            "energy": attrs_after.energy,
            "happiness": attrs_after.happiness,
        })
    except RuntimeError:
        message = f"{dragon['name']} nods -- today's progress has been recorded."

    return LogSubmitResponse(
        dragon=DragonOut(name=dragon["name"], stage=evo.stage, xp=new_xp, **vars(attrs_after)),
        xp_gained=xp_gained,
        evolved=evo.evolved,
        companion_message=message,
    )
