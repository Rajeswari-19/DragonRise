"""
AI companion: builds the prompt sent to Gemini so the dragon speaks with
continuity (remembers streaks, recent struggles, evolution stage) instead of
generic "good job" responses, and calls the Gemini API.

Requires GEMINI_API_KEY in your environment (see backend/.env.example).
"""

import os
import httpx

GEMINI_API_URL = (
    "https://generativelanguage.googleapis.com/v1beta/models/"
    "gemini-2.0-flash:generateContent"
)


SYSTEM_VOICE = """You are a dragon companion belonging to the user -- not a
generic assistant. You speak as "we" about progress ("we've been drinking
enough water") and refer to yourself in dragon terms (wings, scales, fire,
flight) when it fits naturally. You are warm, a little playful, and
emotionally present, but never saccharine or repetitive -- vary your phrasing
day to day. You reference specific real facts given to you (streaks, recent
habits, stage, mood) rather than speaking in vague generalities. When the
user has neglected a habit, you are gently honest about it, not scolding.
Keep responses to 2-4 sentences unless writing a full journal entry.
"""


def build_context_block(context: dict) -> str:
    """Turn structured user/dragon state into a compact text block the model
    can ground its response in."""
    lines = [
        f"Dragon name: {context.get('dragon_name')}",
        f"Evolution stage: {context.get('stage')}",
        f"Current overall streak: {context.get('overall_streak')} days",
        f"Today's habits logged: {context.get('todays_summary')}",
        f"Yesterday's habits: {context.get('yesterdays_summary')}",
        f"Recent achievements: {context.get('recent_achievements') or 'none new'}",
        f"Notable recent memory: {context.get('friendship_memory') or 'none yet'}",
        f"Dragon health: {context.get('health')}, energy: {context.get('energy')}, "
        f"happiness: {context.get('happiness')}",
    ]
    return "\n".join(lines)


async def generate_companion_message(context: dict, user_message: str | None = None) -> str:
    """Call Gemini with the system voice + grounded context. If user_message
    is provided, this is a chat turn; otherwise it's an unprompted daily
    check-in message (e.g. shown on the dashboard after a log is submitted)."""

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not set in the environment")

    context_block = build_context_block(context)
    prompt = f"{SYSTEM_VOICE}\n\nContext:\n{context_block}\n\n"
    if user_message:
        prompt += f"The user just said: \"{user_message}\"\nRespond as the dragon."
    else:
        prompt += "Write a short, unprompted message the dragon says to the user right now, grounded in the context above."

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.9, "maxOutputTokens": 200},
    }

    async with httpx.AsyncClient(timeout=20) as client:
        resp = await client.post(
            f"{GEMINI_API_URL}?key={api_key}",
            json=payload,
        )
        resp.raise_for_status()
        data = resp.json()

    try:
        return data["candidates"][0]["content"]["parts"][0]["text"].strip()
    except (KeyError, IndexError):
        return "…the dragon tilts its head, unsure what to say."


async def generate_journal_entry(context: dict) -> str:
    """End-of-day journal entry, written in the dragon's voice, saved
    permanently to journal_entries."""
    context_block = build_context_block(context)
    prompt = (
        f"{SYSTEM_VOICE}\n\nContext:\n{context_block}\n\n"
        "Write today's journal entry (3-5 sentences) in the dragon's voice, "
        "reflecting on what happened today and hinting at tomorrow."
    )

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not set in the environment")

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.85, "maxOutputTokens": 300},
    }
    async with httpx.AsyncClient(timeout=20) as client:
        resp = await client.post(f"{GEMINI_API_URL}?key={api_key}", json=payload)
        resp.raise_for_status()
        data = resp.json()

    try:
        return data["candidates"][0]["content"]["parts"][0]["text"].strip()
    except (KeyError, IndexError):
        return "The dragon was too tired to write tonight."
