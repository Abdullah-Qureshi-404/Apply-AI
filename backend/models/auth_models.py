"""
ApplyAI Authentication Models

Pydantic models for signup and login requests/responses.
"""

from pydantic import BaseModel, EmailStr


class SignupRequest(BaseModel):
    """
    Signup request body.
    """

    email: EmailStr
    password: str
    full_name: str


class LoginRequest(BaseModel):
    """
    Login request body.
    """

    email: EmailStr
    password: str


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