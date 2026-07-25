"""
ApplyAI Resume Embedder

Flow:

PDF
 ↓
Extract Text
 ↓
Create Chunks
 ↓
Voyage Embeddings
 ↓
Pinecone Storage
 ↓
Update Database
"""

import io
import uuid

from pypdf import PdfReader
from fastapi import HTTPException


from core.supabase import supabase
from core.voyage import (
    voyage_client,
    VOYAGE_MODEL
)

from core.pinecone import pinecone_index


BUCKET_NAME = "resumes"


CHUNK_SIZE = 800


def download_pdf(storage_path: str):
    """
    Download PDF from Supabase storage.
    """

    try:

        file_bytes = (
            supabase.storage
            .from_(BUCKET_NAME)
            .download(storage_path)
        )

        return file_bytes


    except Exception as error:

        raise Exception(
            f"PDF download failed: {error}"
        )



def extract_text(pdf_bytes: bytes):
    """
    Extract text from PDF.
    """

    try:

        pdf_file = io.BytesIO(pdf_bytes)

        reader = PdfReader(pdf_file)


        text = ""


        for page in reader.pages:

            page_text = (
                page.extract_text()
                or ""
            )

            text += page_text + "\n"


        if not text.strip():

            raise Exception(
                "No text found in PDF"
            )


        return text.strip()


    except Exception as error:

        raise Exception(
            f"PDF extraction failed: {error}"
        )



def create_chunks(
    text: str
):
    """
    Split text into smaller chunks.

    Used for better RAG retrieval.
    """

    words = text.split()


    chunks = []


    current_chunk = []


    current_size = 0



    for word in words:


        current_chunk.append(word)

        current_size += 1


        if current_size >= CHUNK_SIZE:


            chunks.append(
                " ".join(current_chunk)
            )


            current_chunk = []

            current_size = 0



    if current_chunk:

        chunks.append(
            " ".join(current_chunk)
        )


    return chunks



def update_embedding_status(
    resume_id: str
):
    """
    Mark resume as embedded.
    """

    supabase.table(
        "resumes"
    ).update(
        {
            "is_embedded": True
        }
    ).eq(
        "id",
        resume_id
    ).execute()



def embed_resume(
    storage_path: str,
    user_id: str,
    resume_type: str,
    source_file: str,
    resume_id: str
):
    """
    Create and store resume embeddings.
    """

    try:


        print(
            "Downloading resume..."
        )


        pdf_bytes = download_pdf(
            storage_path
        )


        print(
            "Extracting text..."
        )


        text = extract_text(
            pdf_bytes
        )


        print(
            "Creating chunks..."
        )


        chunks = create_chunks(
            text
        )


        if not chunks:

            raise Exception(
                "No chunks created"
            )


        print(
            f"{len(chunks)} chunks created"
        )


        print(
            "Generating embeddings..."
        )


        embedding_response = (
            voyage_client.embed(
                chunks,
                model=VOYAGE_MODEL
            )
        )


        embeddings = (
            embedding_response
            .embeddings
        )



        vectors = []


        for index, chunk in enumerate(chunks):


            vectors.append(
                {
                    "id":
                    f"{user_id}-{uuid.uuid4()}",


                    "values":
                    embeddings[index],


                    "metadata":
                    {
                        "user_id": user_id,

                        "resume_type":
                        resume_type,

                        "source_file":
                        source_file,

                        "chunk_text":
                        chunk
                    }
                }
            )



        print(
            "Saving vectors..."
        )


        pinecone_index.upsert(
            vectors=vectors,
            namespace=user_id
        )


        update_embedding_status(
            resume_id
        )


        print(
            "Embedding completed"
        )


        return {

            "chunks_embedded":
            len(vectors),

            "status":
            "completed"
        }



    except Exception as error:


        raise HTTPException(
            status_code=500,
            detail=f"Embedding failed: {error}"
        )