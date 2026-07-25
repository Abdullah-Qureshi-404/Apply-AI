"""
ApplyAI Job Routes

Handles job description API requests.

Business logic:
services/job_service.py
"""

from fastapi import APIRouter, Depends, HTTPException

from middleware.auth_guard import get_current_user

from schemas.job_schema import (
    JobAnalyzeRequest,
    JobAnalysisResponse
)

from services.job_service import (
    analyze_job_description
)


router = APIRouter()



@router.post(
    "/analyze",
    response_model=JobAnalysisResponse
)
def analyze_job(
    data: JobAnalyzeRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    Analyze job description.
    """

    if len(data.job_description) < 100:

        raise HTTPException(
            status_code=400,
            detail="Job description must be at least 100 characters"
        )


    return analyze_job_description(
        data.job_description
    )