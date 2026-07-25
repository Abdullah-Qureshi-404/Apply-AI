"""
ApplyAI Authentication Schemas

Defines request and response validation models.

Schemas only validate data.
Business logic stays in services.
"""

from pydantic import BaseModel, EmailStr, Field


class SignupRequest(BaseModel):
    """
    User signup request.
    """

    email: EmailStr

    password: str = Field(
        ...,
        min_length=8,
        description="Password must be at least 8 characters"
    )

    full_name: str = Field(
        ...,
        min_length=2,
        max_length=100
    )


class LoginRequest(BaseModel):
    """
    User login request.
    """

    email: EmailStr

    password: str = Field(
        ...,
        min_length=8
    )


class SignupResponse(BaseModel):
    """
    Signup response.
    """

    user_id: str
    email: str
    message: str


class LoginResponse(BaseModel):
    """
    Login response.
    """

    access_token: str
    token_type: str
    user_id: str


class LogoutResponse(BaseModel):
    """
    Logout response.
    """

    message: str