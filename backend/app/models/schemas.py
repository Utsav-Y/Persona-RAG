from pydantic import BaseModel, Field
from typing import List, Optional, Any, Literal
from datetime import datetime

class PersonaBase(BaseModel):
    name: str
    expertise_level: str
    tone: str
    reading_level: int
    interests: List[str]
    preferred_platforms: List[str]
    vocabulary_notes: Optional[str] = None

class PersonaCreate(PersonaBase):
    pass

class PersonaResponse(PersonaBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

class DocumentBase(BaseModel):
    title: str
    source_url_or_filename: str
    source_type: str

class DocumentResponse(DocumentBase):
    id: int
    ingested_at: datetime

    class Config:
        from_attributes = True

class GenerateRequest(BaseModel):
    topic: str
    persona_id: Optional[int] = None
    platforms: List[str]
    retrieval_mode: Optional[str] = "auto"  # "kb", "internet", "auto"

class QuestionPaperRequest(BaseModel):
    topic: str = Field(min_length=1, max_length=2000)
    rbt_levels: List[str] = Field(
        default=["remember", "understand", "apply", "analyze", "evaluate", "create"],
        description="Revised Bloom's Taxonomy levels to include: remember, understand, apply, analyze, evaluate, create"
    )
    mcq_count: int = Field(default=5, ge=0, le=20, description="Number of MCQs to generate")
    short_count: int = Field(default=3, ge=0, le=10, description="Number of short answer questions")
    long_count: int = Field(default=2, ge=0, le=5, description="Number of long answer questions")
    retrieval_mode: Literal["kb", "internet", "auto"] = "auto"  # "kb", "internet", "auto"
    document_ids: Optional[List[int]] = None


