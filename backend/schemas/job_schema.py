"""
ApplyAI Job Schemas

Defines request and response formats
for job analysis.
"""

from pydantic import BaseModel


class JobAnalyzeRequest(BaseModel):
    """
    Job description input.
    """

    job_description: str



class JobAnalysisResponse(BaseModel):
    """
    Structured job information.
    """

    job_title: str
    company: str
    required_skills: list[str]
    preferred_skills: list[str]
    experience_level: str
    key_responsibilities: list[str]