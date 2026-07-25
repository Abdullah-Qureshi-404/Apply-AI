"""
ApplyAI Resume Composer

Responsibilities:
- Take retrieved resume chunks
- Send context to Groq LLM
- Generate tailored resume JSON
- Prevent hallucination by forcing model
  to use only retrieved information
"""

import json
import re

from fastapi import HTTPException

from core.groq_client import (
    groq_client,
    GROQ_MODEL
)



def clean_json_response(
    content: str
):
    """
    Clean AI response and convert into JSON.
    """

    try:

        # Remove markdown formatting
        content = (
            content
            .replace("```json", "")
            .replace("```", "")
            .strip()
        )


        # Extract JSON object if extra text exists
        match = re.search(
            r"\{.*\}",
            content,
            re.DOTALL
        )


        if match:
            content = match.group()


        return json.loads(
            content
        )


    except Exception:

        raise HTTPException(
            status_code=500,
            detail="AI returned invalid JSON"
        )



def build_resume_prompt(
    retrieved_chunks: list,
    job_description: str
):
    """
    Create prompt for resume generation.
    """


    if not retrieved_chunks:

        raise HTTPException(
            status_code=400,
            detail="No resume information found"
        )


    context = ""


    for index, chunk in enumerate(
        retrieved_chunks
    ):

        context += f"""

RESUME CHUNK {index + 1}

Section:
{chunk.get("section")}

Resume Type:
{chunk.get("resume_type")}

Content:
{chunk.get("chunk_text")}

-------------------------

"""


    prompt = f"""

You are an expert resume writer.

Create a tailored resume for the job description.

IMPORTANT RULES:

1. Use ONLY information from the resume chunks.

2. NEVER invent:
- skills
- technologies
- companies
- projects
- experience
- achievements

3. If information is missing,
leave that field empty.

JOB DESCRIPTION:

{job_description}


RESUME INFORMATION:

{context}


Return ONLY valid JSON.

Use exactly this format:

{{
 "summary": "",

 "skills": [],

 "experience": [
    {{
      "title": "",
      "company": "",
      "duration": "",
      "bullets": []
    }}
 ],

 "projects": [
    {{
      "name": "",
      "description": "",
      "tech_stack": []
    }}
 ],

 "education": {{
      "degree": "",
      "institution": "",
      "year": ""
 }}
}}

"""


    return prompt



def generate_resume(
    retrieved_chunks: list,
    job_description: str
):
    """
    Generate tailored resume JSON.
    """


    try:

        prompt = build_resume_prompt(
            retrieved_chunks,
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
                        (
                            "You generate only valid "
                            "JSON objects."
                        )
                    },

                    {
                        "role": "user",
                        "content": prompt
                    }

                ],


                response_format={
                    "type": "json_object"
                },


                temperature=0.2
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


    except HTTPException:
        raise


    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Resume generation failed: {str(error)}"
        )