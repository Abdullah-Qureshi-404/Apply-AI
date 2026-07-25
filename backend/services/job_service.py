"""
ApplyAI Job Service

Responsibilities:
- Analyze job description
- Extract structured information using Groq
- Return clean JSON
"""

import json
import re

from fastapi import HTTPException

from core.groq_client import (
    groq_client,
    GROQ_MODEL
)


def clean_json_response(content: str):
    """
    Remove markdown and extra text
    from AI response.
    """

    try:

        # Remove markdown json blocks
        content = content.replace(
            "```json",
            ""
        )

        content = content.replace(
            "```",
            ""
        )

        content = content.strip()


        # Find JSON object
        match = re.search(
            r"\{.*\}",
            content,
            re.DOTALL
        )


        if match:

            content = match.group()


        return json.loads(content)


    except Exception:

        raise Exception(
            "AI returned invalid JSON"
        )



def build_job_prompt(
    job_description: str
):
    """
    Create Groq prompt.
    """

    return f"""

Analyze this job description.

Extract:

- job_title
- company
- required_skills
- preferred_skills
- experience_level
- key_responsibilities


Rules:

- Return ONLY JSON.
- No markdown.
- No explanation.
- No ```.


JSON format:

{{
 "job_title": "",
 "company": "",
 "required_skills": [],
 "preferred_skills": [],
 "experience_level": "",
 "key_responsibilities": []
}}


Job Description:

{job_description}

"""



def analyze_job_description(
    job_description: str
):
    """
    Analyze job description.
    """

    try:

        prompt = build_job_prompt(
            job_description
        )


        response = (
            groq_client
            .chat
            .completions
            .create(
                model=GROQ_MODEL,

                messages=[
                    {
                        "role": "system",
                        "content":
                        "Return only valid JSON."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],

                temperature=0
            )
        )


        content = (
            response
            .choices[0]
            .message
            .content
        )


        return clean_json_response(
            content
        )


    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Job analysis failed: {str(error)}"
        )