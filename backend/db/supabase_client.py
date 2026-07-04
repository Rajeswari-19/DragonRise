import os
from supabase import create_client, Client

_client: Client | None = None


def get_supabase() -> Client:
    """Lazily create a single shared Supabase client using the service-role
    key (backend-only -- never expose this key to the frontend)."""
    global _client
    if _client is None:
        url = os.environ.get("SUPABASE_URL")
        key = os.environ.get("SUPABASE_SERVICE_ROLE_KEY")
        if not url or not key:
            raise RuntimeError(
                "SUPABASE_URL / SUPABASE_SERVICE_ROLE_KEY missing from environment. "
                "Copy backend/.env.example to backend/.env and fill in your project values."
            )
        _client = create_client(url, key)
    return _client
