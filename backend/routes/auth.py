"""
ApplyAI Authentication Routes

Only handles HTTP requests.

Business logic:
services/auth_service.py
"""


from fastapi import APIRouter, Depends, Header

from middleware.auth_guard import get_current_user

from schemas.auth_schema import (
    SignupRequest,
    SignupResponse,
    LoginRequest,
    LoginResponse,
    LogoutResponse
)

from services.auth_service import (
    signup_user,
    login_user,
    logout_user
)



router = APIRouter()



@router.post(
    "/signup",
    response_model=SignupResponse
)
def signup(
    data: SignupRequest
):
    """
    Register new user.
    """

    return signup_user(
        email=data.email,
        password=data.password,
        full_name=data.full_name
    )



@router.post(
    "/login",
    response_model=LoginResponse
)
def login(
    data: LoginRequest
):
    """
    Login user.
    """

    return login_user(
        email=data.email,
        password=data.password
    )



@router.post(
    "/logout",
    response_model=LogoutResponse
)
def logout(
    authorization: str = Header(...),
    current_user: dict = Depends(get_current_user)
):
    """
    Logout authenticated user.
    """

    token = authorization.replace(
        "Bearer ",
        ""
    )


    return logout_user(
        token
    )