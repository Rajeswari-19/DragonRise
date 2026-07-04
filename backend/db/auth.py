from fastapi import Header, HTTPException
from .supabase_client import get_supabase


async def get_current_user_id(authorization: str = Header(...)) -> str:
    """Frontend sends the Supabase session access token as:
    Authorization: Bearer <token>
    We verify it against Supabase Auth and return the user's id."""
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing bearer token")

    token = authorization.removeprefix("Bearer ").strip()
    supabase = get_supabase()
    try:
        user_resp = supabase.auth.get_user(token)
        user = user_resp.user
        if not user:
            raise ValueError("no user")
        return user.id
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired session")
