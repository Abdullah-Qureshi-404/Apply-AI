"""
ApplyAI Generate Routes

Triggers AI resume generation.

Business logic:
services/generate_service.py
"""

from fastapi import APIRouter, Depends

from middleware.auth_guard import get_current_user

from services.generate_service import (
    generate_resume_content
)

from schemas.job_schema import (
    JobAnalyzeRequest
)


router = APIRouter()



@router.post("/resume")
def generate(
    data: JobAnalyzeRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    Generate tailored resume.
    """

    return generate_resume_content(
        user_id=current_user["user_id"],
        job_description=data.job_description
    )