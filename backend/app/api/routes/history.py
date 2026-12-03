from fastapi import APIRouter, HTTPException
from app.db.session import SessionLocal
from app.models.db_models import GenerationRequest, GeneratedContent, Persona
from pydantic import BaseModel
from typing import Optional

router = APIRouter()

@router.get("")
def list_history():
    """List all past generation requests with their results."""
    db = SessionLocal()
    try:
        requests = db.query(GenerationRequest).order_by(GenerationRequest.created_at.desc()).all()
        result = []
        for req in requests:
            persona = db.query(Persona).filter(Persona.id == req.persona_id).first()
            contents = db.query(GeneratedContent).filter(GeneratedContent.request_id == req.id).all()
            result.append({
                "id": req.id,
                "topic": req.topic,
                "persona_name": persona.name if persona else "Unknown",
                "persona_id": req.persona_id,
                "platforms": req.platforms,
                "status": req.status,
                "created_at": req.created_at.isoformat() if req.created_at else None,
                "contents": [
                    {
                        "id": c.id,
                        "platform": c.platform,
                        "quality_score": c.quality_score,
                        "hallucination_rate": c.hallucination_rate,
                        "citation_coverage": c.citation_coverage,
                    }
                    for c in contents
                ]
            })
        return result
    finally:
        db.close()


@router.get("/{content_id}")
def get_history_detail(content_id: int):
    """Get full breakdown for a specific generated content item."""
    db = SessionLocal()
    try:
        content = db.query(GeneratedContent).filter(GeneratedContent.id == content_id).first()
        if not content:
            raise HTTPException(status_code=404, detail="Content not found")
        
        req = db.query(GenerationRequest).filter(GenerationRequest.id == content.request_id).first()
        persona = db.query(Persona).filter(Persona.id == req.persona_id).first() if req else None
        
        return {
            "id": content.id,
            "request_id": content.request_id,
            "topic": req.topic if req else "Unknown",
            "persona_name": persona.name if persona else "Unknown",
            "platform": content.platform,
            "draft_text": content.draft_text,
            "final_text": content.final_text,
            "quality_score": content.quality_score,
            "hallucination_rate": content.hallucination_rate,
            "citation_coverage": content.citation_coverage,
            "created_at": content.created_at.isoformat() if content.created_at else None,
        }
    finally:
        db.close()


class FeedbackRequest(BaseModel):
    rating: int  # 1–5
    comment: Optional[str] = None


@router.post("/{content_id}/feedback")
def submit_feedback(content_id: int, feedback: FeedbackRequest):
    """Submit user feedback/rating for a generation (for future trust evaluation)."""
    db = SessionLocal()
    try:
        content = db.query(GeneratedContent).filter(GeneratedContent.id == content_id).first()
        if not content:
            raise HTTPException(status_code=404, detail="Content not found")
        
        # For now we just acknowledge the feedback. A production system would store this
        # in a dedicated feedback table.
        return {
            "status": "received",
            "content_id": content_id,
            "rating": feedback.rating,
            "comment": feedback.comment,
        }
    finally:
        db.close()
