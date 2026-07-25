"""
ApplyAI Resume Generation Service

Connects complete AI pipeline:

Job Description
        |
        ↓
Job Analysis
        |
        ↓
Pinecone Retriever
        |
        ↓
Groq Composer
        |
        ↓
Generated Resume JSON
"""


from fastapi import HTTPException


from rag.retriever import (
    search_chunks
)


from rag.composer import (
    generate_resume
)


from services.job_service import (
    analyze_job_description
)



def generate_resume_content(
    user_id: str,
    job_description: str
):
    """
    Generate tailored resume content.
    """


    try:

        # Analyze job description
        job_analysis = analyze_job_description(
            job_description
        )


        # Retrieve relevant resume chunks
        chunks = search_chunks(
            job_description,
            user_id
        )


        if not chunks:

            raise HTTPException(
                status_code=404,
                detail=
                "No resumes uploaded yet. Please upload resumes first."
            )


        # Generate resume JSON
        resume_content = generate_resume(
            chunks,
            job_description
        )


        return {

            "job_analysis": job_analysis,

            "resume_content": resume_content

        }



    except HTTPException:

        raise



    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Resume generation failed: {str(error)}"
        )