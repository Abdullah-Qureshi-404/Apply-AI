from supabase import create_client

SUPABASE_URL="https://twklxrdaopzgpxrjgltb.supabase.co"
SUPABASE_SERVICE_KEY="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InR3a2x4cmRhb3B6Z3B4cmpnbHRiIiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImlhdCI6MTc4NDcwOTE4OCwiZXhwIjoyMTAwMjg1MTg4fQ.2KpEwVH2N_E71tRt2lpe1Uf_UCYrPyy-4kiD6yFE12g"


supabase = create_client(
    SUPABASE_URL,
    SUPABASE_SERVICE_KEY
)


response = supabase.auth.sign_in_with_password(
    {
        "email": "applyai.test2026@gmail.com",
        "password": "123456789"
    }
)


print("ACCESS TOKEN:")
print(response.session.access_token)
