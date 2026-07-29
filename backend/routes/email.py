"""
=========================================================
ApplyAI Email Routes
=========================================================

Handles AI email generation API requests.

Business logic:
services/email_service.py
"""

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from middleware.auth_guard import get_current_user
from services.email_service import generate_outreach_email


class EmailGenerateRequest(BaseModel):
    job_title: str
    company_name: str
    job_description: str


router = APIRouter()


@router.post("/generate")
def generate_email(
    data: EmailGenerateRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    Generate personalized outreach email based on job details and resume context.
    """

    return generate_outreach_email(
        user_id=current_user["user_id"],
        job_title=data.job_title,
        company_name=data.company_name,
        job_description=data.job_description,
    )
