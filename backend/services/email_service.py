"""
=========================================================
ApplyAI Email Generation Service
=========================================================

Generates personalized outreach email using RAG resume context and Groq LLM.
"""

import json
import re
from fastapi import HTTPException

from core.groq_client import groq_client, GROQ_MODEL
from rag.retriever import search_chunks


def generate_outreach_email(
    user_id: str,
    job_title: str,
    company_name: str,
    job_description: str,
):
    """
    Generate personalized outreach application email based on user's resume chunks.
    """
    try:
        # Retrieve relevant resume chunks using existing RAG retriever
        chunks = search_chunks(
            job_description=job_description,
            user_id=user_id
        )

        if not chunks:
            raise HTTPException(
                status_code=404,
                detail="No resumes uploaded yet. Please upload a resume first."
            )

        resume_context = "\n\n".join([chunk["chunk_text"] for chunk in chunks])

        prompt = f"""
You are an expert career assistant. Write a professional, personalized application email for a job candidate.

Job Title: {job_title}
Company Name: {company_name}

Job Description:
{job_description}

Candidate's Resume Context (RAG Retrieved):
{resume_context}

CRITICAL RULES:
- Do NOT invent, assume, or hallucinate any skills, experiences, projects, or achievements not explicitly stated in the Candidate's Resume Context.
- Only rephrase and highlight facts directly present in the Candidate's Resume Context.
- Use placeholders like [Your Name] or [Your Contact Information] for missing candidate contact details.
- Return ONLY a valid JSON object with keys "subject" and "body".
- Do NOT wrap in markdown formatting or triple backticks.

JSON format:
{{
  "subject": "Application for {job_title} at {company_name}",
  "body": "Dear Hiring Manager..."
}}
"""

        response = groq_client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "Return only valid JSON object with 'subject' and 'body' keys."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.2
        )

        content = response.choices[0].message.content or ""
        content = content.replace("```json", "").replace("```", "").strip()

        match = re.search(r"\{.*\}", content, re.DOTALL)
        if match:
            content = match.group()

        parsed = json.loads(content)

        return {
            "subject": parsed.get("subject", f"Application for {job_title} at {company_name}"),
            "body": parsed.get("body", "")
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Email generation failed: {str(error)}"
        )
