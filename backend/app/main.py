import os
import sys

# Ensure parent directory (backend) and current directory are on sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.api.routes import corpus, generate, personas, history, questionpaper, assessments, students
from app.db.session import engine, SessionLocal
from app.models import db_models
from sqlalchemy import inspect, text


db_models.Base.metadata.create_all(bind=engine)

def ensure_assessment_schema():
    """Add new student/test columns to existing SQLite databases."""
    if engine.url.get_backend_name() != "sqlite":
        return
    existing = {column["name"] for column in inspect(engine).get_columns("students")}
    with engine.begin() as connection:
        if "password_hash" not in existing:
            connection.execute(text("ALTER TABLE students ADD COLUMN password_hash VARCHAR"))
        existing_results = {column["name"] for column in inspect(engine).get_columns("assessment_results")}
        if "answers" not in existing_results:
            connection.execute(text("ALTER TABLE assessment_results ADD COLUMN answers JSON"))
        if "submitted_at" not in existing_results:
            connection.execute(text("ALTER TABLE assessment_results ADD COLUMN submitted_at DATETIME"))

ensure_assessment_schema()

def seed_db():
    db = SessionLocal()
    try:
        # Check if personas exist
        if db.query(db_models.Persona).count() == 0:
            default_personas = [
                db_models.Persona(
                    name="Tech-savvy professional",
                    expertise_level="expert",
                    tone="technical",
                    reading_level=12,
                    interests=["AI", "Software Engineering", "System Architecture"],
                    preferred_platforms=["blog", "linkedin"],
                    vocabulary_notes="Assume familiarity with ML terms and programming concepts. Use precise terminology."
                ),
                db_models.Persona(
                    name="General consumer (no technical background)",
                    expertise_level="beginner",
                    tone="conversational",
                    reading_level=8,
                    interests=["Technology impact on daily life", "Gadgets", "Simplicity"],
                    preferred_platforms=["blog", "newsletter"],
                    vocabulary_notes="Avoid jargon. Use analogies to explain complex topics."
                ),
                db_models.Persona(
                    name="Domain expert / practitioner",
                    expertise_level="expert",
                    tone="formal",
                    reading_level=14,
                    interests=["Deep dives", "Research papers", "Implementation details"],
                    preferred_platforms=["blog", "newsletter"],
                    vocabulary_notes="Provide in-depth analysis. Cite sources heavily. Maintain academic or professional rigor."
                ),
                db_models.Persona(
                    name="Student / learner",
                    expertise_level="intermediate",
                    tone="casual",
                    reading_level=10,
                    interests=["Tutorials", "Core concepts", "Practical examples"],
                    preferred_platforms=["blog", "twitter"],
                    vocabulary_notes="Explain the 'why' before the 'how'. Use bold text for key terms."
                )
            ]
            db.add_all(default_personas)
            db.commit()
    finally:
        db.close()

seed_db()

from app.core.assessment.seed import seed_assessment_data
with SessionLocal() as db:
    seed_assessment_data(db)

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Fact-verified, audience-aware content generation platform.",
)

# Allow all origins (Vercel, localhost dev). You can restrict this later in production.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(corpus.router, prefix="/api/v1/corpus", tags=["corpus"])
app.include_router(generate.router, prefix="/api/v1/generate", tags=["generate"])
app.include_router(personas.router, prefix="/api/v1/personas", tags=["personas"])
app.include_router(history.router, prefix="/api/v1/history", tags=["history"])
app.include_router(questionpaper.router, prefix="/api/v1/questionpaper", tags=["questionpaper"])

app.include_router(assessments.router, prefix="/api/v1/assessments", tags=["assessments"])
app.include_router(students.router, prefix="/api/v1/students", tags=["students"])

@app.get("/api/v1/health")
def health_check():
    return {"status": "ok", "version": settings.VERSION}
