"""
ApplyAI JWT Authentication Guard

Protects private routes.

Flow:

JWT Token
   |
   ↓
Supabase verification
   |
   ↓
user_id extracted
"""


from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from core.supabase import supabase



security = HTTPBearer()



def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """
    Verify Supabase JWT token.
    """

    try:

        token = credentials.credentials


        response = supabase.auth.get_user(
            token
        )


        if not response.user:

            raise HTTPException(
                status_code=401,
                detail="Invalid authentication token"
            )


        return {
            "user_id": response.user.id,
            "email": response.user.email
        }


    except HTTPException:
        raise


    except Exception:

        raise HTTPException(
            status_code=401,
            detail="Authentication failed"
        )