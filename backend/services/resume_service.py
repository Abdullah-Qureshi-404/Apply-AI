"""
=========================================================
ApplyAI Resume Service
=========================================================

Business logic for the Resume module.

Responsibilities:
- Validate uploaded resume
- Upload PDF to Supabase Storage
- Save resume metadata
- Fetch user resumes
- Delete user resume

The embedding pipeline will be connected later.
"""

import uuid

from fastapi import HTTPException, UploadFile

from core.supabase import supabase
from rag.embedder import embed_resume, extract_text


BUCKET_NAME = "resumes"


def upload_resume(
    user_id: str,
    file: UploadFile,
    resume_type: str,
):
    """
    Upload a user's resume.
    """

    try:

        # -----------------------------
        # Validate filename
        # -----------------------------
        if not file.filename:
            raise HTTPException(
                status_code=400,
                detail="No file selected."
            )

        # -----------------------------
        # Validate PDF
        # -----------------------------
        if not file.filename.lower().endswith(".pdf"):
            raise HTTPException(
                status_code=400,
                detail="Only PDF files are allowed."
            )

        # -----------------------------
        # Read file
        # -----------------------------
        file_bytes = file.file.read()

        if len(file_bytes) == 0:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty."
            )

        # -----------------------------
        # Extract raw resume text
        # -----------------------------
        extracted_text = ""
        try:
            extracted_text = extract_text(file_bytes)
        except Exception:
            pass

        # -----------------------------
        # Generate unique filename
        # -----------------------------
        unique_name = (
            f"{uuid.uuid4()}_{file.filename}"
        )

        storage_path = (
            f"{user_id}/{unique_name}"
        )

        # -----------------------------
        # Upload to Supabase Storage
        # -----------------------------
        upload_response = (
            supabase.storage
            .from_(BUCKET_NAME)
            .upload(
                path=storage_path,
                file=file_bytes,
                file_options={
                    "content-type": "application/pdf"
                }
            )
        )

        if upload_response is None:
            raise HTTPException(
                status_code=500,
                detail="Failed to upload resume."
            )

        # -----------------------------
        # Save metadata
        # -----------------------------
        try:
            response = (
                supabase.table("resumes")
                .insert(
                    {
                        "user_id": user_id,
                        "file_name": unique_name,
                        "resume_type": resume_type,
                        "storage_path": storage_path,
                        "is_embedded": False,
                        "extracted_text": extracted_text,
                    }
                )
                .execute()
            )
        except Exception:
            response = (
                supabase.table("resumes")
                .insert(
                    {
                        "user_id": user_id,
                        "file_name": unique_name,
                        "resume_type": resume_type,
                        "storage_path": storage_path,
                        "is_embedded": False,
                    }
                )
                .execute()
            )

        if not response.data:
            raise HTTPException(
                status_code=500,
                detail="Failed to save resume."
            )

        resume = response.data[0]

        # ------------------------------------
        # Embedding hook (next module)
        # ------------------------------------
        #

        
        embedding_result = embed_resume(
            source_file=unique_name,
            user_id=user_id,
            storage_path=storage_path,
            resume_type=resume_type,
            resume_id=resume["id"]
)
        

        return {
            "resume_id": resume["id"],
            "file_name": unique_name,
            "resume_type": resume_type,
            "status": "uploaded",
            "embedding": embedding_result
        }

    except HTTPException:
        raise

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Resume upload failed: {error}"
        )


def get_user_resumes(
    user_id: str,
):
    """
    Return all resumes
    belonging to the user.
    """

    try:

        response = (
            supabase.table("resumes")
            .select("*")
            .eq("user_id", user_id)
            .order(
                "uploaded_at",
                desc=True
            )
            .execute()
        )

        resumes = []

        for resume in response.data:

            resumes.append(
                {
                    "resume_id": resume["id"],
                    "file_name": resume["file_name"],
                    "resume_type": resume["resume_type"],
                    "uploaded_at": resume["uploaded_at"],
                    "is_embedded": resume["is_embedded"],
                }
            )

        return resumes

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch resumes: {error}"
        )


def delete_resume(
    user_id: str,
    resume_id: str,
):
    """
    Delete a user's resume.
    """

    try:

        response = (
            supabase.table("resumes")
            .select("*")
            .eq("id", resume_id)
            .eq("user_id", user_id)
            .execute()
        )

        if not response.data:

            raise HTTPException(
                status_code=404,
                detail="Resume not found."
            )

        resume = response.data[0]

        # -----------------------------
        # Delete from Storage
        # -----------------------------
        supabase.storage.from_(
            BUCKET_NAME
        ).remove(
            [
                resume["storage_path"]
            ]
        )

        # -----------------------------
        # Delete from Database
        # -----------------------------
        supabase.table(
            "resumes"
        ).delete().eq(
            "id",
            resume_id
        ).execute()

        return {
            "message": "Resume deleted successfully"
        }

    except HTTPException:
        raise

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Delete failed: {error}"
        )