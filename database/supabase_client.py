from supabase import create_client
from core.config import SUPABASE_URL, SUPABASE_SECRET_KEY

supabase = create_client(
    SUPABASE_URL,
    SUPABASE_SECRET_KEY
)

print("SUPABASE_URL =", SUPABASE_URL)
print("SUPABASE_KEY_PREFIX =", SUPABASE_SECRET_KEY[:10] if SUPABASE_SECRET_KEY else None)