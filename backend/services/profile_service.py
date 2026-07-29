"""
=========================================================
ApplyAI Profile Service
=========================================================

Extracts user profile intelligence (skills, experience)
from all uploaded resumes using Groq LLM.
"""

import json
import re
from fastapi import HTTPException

from core.supabase import supabase
from core.groq_client import groq_client, GROQ_MODEL
from rag.embedder import download_pdf, extract_text


def get_user_profile(user_id: str):
    """
    Generate skills and experience profile from user's uploaded resumes.
    """

    try:

        response = (
            supabase.table("resumes")
            .select("*")
            .eq("user_id", user_id)
            .execute()
        )

        resumes = response.data or []

        if not resumes:
            return {
                "user_id": user_id,
                "skills": [],
                "experience": []
            }

        combined_texts = []

        for resume in resumes:
            text = resume.get("extracted_text")
            if not text:
                storage_path = resume.get("storage_path")
                if storage_path:
                    try:
                        pdf_bytes = download_pdf(storage_path)
                        text = extract_text(pdf_bytes)
                    except Exception:
                        text = ""
            if text:
                combined_texts.append(text)

        full_resume_text = "\n\n--- RESUME DOCUMENT ---\n\n".join(combined_texts)

        if not full_resume_text.strip():
            return {
                "user_id": user_id,
                "skills": [],
                "experience": []
            }

        prompt = f"""
Analyze the following resume text belonging to a user.

Extract:
1. "skills": a list of professional and technical skills explicitly mentioned in the text.
2. "experience": a list of job roles, titles, or professional experience domains explicitly mentioned in the text.

Rules:
- Do NOT invent or hallucinate information. Only extract details directly stated in the resume text.
- Return ONLY a valid JSON object with keys "skills" and "experience".
- No markdown formatting or extra explanation.

Resume Text:
{full_resume_text}
"""

        completion = groq_client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "Return only valid JSON object with 'skills' and 'experience' arrays."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0
        )

        content = completion.choices[0].message.content or ""
        content = content.replace("```json", "").replace("```", "").strip()

        match = re.search(r"\{.*\}", content, re.DOTALL)
        if match:
            content = match.group()

        parsed = json.loads(content)

        return {
            "user_id": user_id,
            "skills": parsed.get("skills", []),
            "experience": parsed.get("experience", [])
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate profile: {str(error)}"
        )
