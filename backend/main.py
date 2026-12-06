
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routes.resume_routes import router as resume_router

app = FastAPI(title="Consultant Resume Parser API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200", "https://consultant-resume-parser-frontend-5quhpbll8-tech-titans-d823.vercel.app"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():

    return {
        "message": "Resume Parser Backend is Running"
    }


app.include_router(resume_router)
