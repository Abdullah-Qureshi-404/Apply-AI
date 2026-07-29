"""
ApplyAI FastAPI Application

Main backend entry point.
"""


from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# from routes import auth
from routes import resume
from routes import job
from routes import generate
from routes import profile
from routes import email


app = FastAPI(
    title="ApplyAI",
    description="AI powered job application assistant",
    version="1.0.0"
)



app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



# app.include_router(
#     auth.router,
#     prefix="/auth",
#     tags=["Authentication"]
# )


app.include_router(
    resume.router,
    prefix="/resumes",
    tags=["Resumes"]
)


app.include_router(
    job.router,
    prefix="/job",
    tags=["Job"]
)


app.include_router(
    generate.router,
    prefix="/generate",
    tags=["Generate"]
)


app.include_router(
    profile.router,
    prefix="/profile",
    tags=["Profile"]
)


app.include_router(
    email.router,
    prefix="/email",
    tags=["Email"]
)



@app.get("/")
def health_check():
    """
    Backend health check.
    """

    return {
        "status": "ApplyAI backend running"
    }