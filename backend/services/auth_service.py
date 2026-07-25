"""
ApplyAI Authentication Service

Authentication is handled by Supabase Auth
from the frontend.

Backend responsibilities:
- Verify JWT token using auth_guard.py
- Get current user information

This file is kept empty because
signup/login/logout are not handled here.
"""


def auth_service_status():
    """
    Placeholder function.

    Authentication is handled by frontend.
    """

    return {
        "message": "Authentication handled by Supabase frontend client"
    }