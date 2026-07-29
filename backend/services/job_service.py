"""
ApplyAI Job Service

Responsibilities:
- Analyze job description
- Extract structured information using Groq
- Return clean JSON
"""

import base64
import json
import re

from fastapi import HTTPException

from core.groq_client import (
    groq_client,
    GROQ_MODEL,
    GROQ_VISION_MODEL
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


def analyze_job_from_image(
    image_bytes: bytes,
    image_media_type: str
):
    """
    Extract job description text from image using Groq vision,
    then reuse analyze_job_description() to produce structured JSON.
    """
    valid_types = ["image/jpeg", "image/png", "image/webp"]
    if image_media_type not in valid_types:
        raise HTTPException(
            status_code=400,
            detail="Unsupported image format. Allowed formats: JPEG, PNG, WEBP"
        )

    try:
        base64_image = base64.b64encode(image_bytes).decode("utf-8")
        data_url = f"data:{image_media_type};base64,{base64_image}"

        vision_prompt = (
            "Extract all job posting text visible in this image screenshot. "
            "Return only the raw text content of the job description, qualifications, and responsibilities. "
            "Do not add markdown formatting or extra commentary."
        )

        response = groq_client.chat.completions.create(
            model=GROQ_VISION_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": vision_prompt},
                        {"type": "image_url", "image_url": {"url": data_url}}
                    ]
                }
            ],
            temperature=0
        )

        extracted_text = response.choices[0].message.content or ""
        # Clean reasoning tags if any
        extracted_text = re.sub(r"<think>.*?</think>", "", extracted_text, flags=re.DOTALL).strip()

        if len(extracted_text) < 20:
            raise HTTPException(
                status_code=400,
                detail="Could not extract readable job description text from the image."
            )

        # Reuse existing job description analysis logic
        return analyze_job_description(extracted_text)

    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Image job analysis failed: {str(error)}"
        )