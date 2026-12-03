import traceback
from fastapi import APIRouter, HTTPException
from app.models.schemas import QuestionPaperRequest
from app.core.questionpaper.paper_assembler import assemble_question_paper
from app.core.questionpaper.prompt_templates import VALID_RBT_KEYS
from app.db.session import SessionLocal
from app.models.db_models import QuestionPaper

router = APIRouter()


@router.post("")
@router.post("/")
async def generate_question_paper(request: QuestionPaperRequest):
    """
    Generate a structured question paper from the corpus using RAG.
    Questions are tagged with Revised Bloom's Taxonomy (RBT) cognitive levels.
    Returns MCQs, Short Answer, and Long Answer questions with an answer key.
    """
    if request.mcq_count + request.short_count + request.long_count == 0:
        raise HTTPException(
            status_code=400,
            detail="At least one question type must have a count greater than 0."
        )

    # Validate RBT levels
    invalid_levels = [l for l in request.rbt_levels if l not in VALID_RBT_KEYS]
    if invalid_levels:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid RBT levels: {invalid_levels}. Valid levels are: {VALID_RBT_KEYS}"
        )

    if not request.rbt_levels:
        raise HTTPException(
            status_code=400,
            detail="At least one RBT level must be selected."
        )

    try:
        result = await assemble_question_paper(
            topic=request.topic,
            rbt_levels=request.rbt_levels,
            mcq_count=request.mcq_count,
            short_count=request.short_count,
            long_count=request.long_count,
            retrieval_mode=request.retrieval_mode,
            document_ids=request.document_ids,
        )

        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])

        return result

    except HTTPException:
        raise
    except Exception as e:
        tb = traceback.format_exc()
        print(f"[QuestionPaper Error]\n{tb}")
        raise HTTPException(status_code=500, detail=f"Question paper generation failed: {str(e)}")


@router.get("/history")
def get_question_paper_history():
    """
    List all previously generated question papers.
    """
    db = SessionLocal()
    try:
        papers = (
            db.query(QuestionPaper)
            .order_by(QuestionPaper.created_at.desc())
            .limit(20)
            .all()
        )
        return [
            {
                "id": p.id,
                "topic": p.topic,
                "difficulty": p.difficulty,
                "total_marks": p.total_marks,
                "created_at": p.created_at.isoformat() if p.created_at else None,
            }
            for p in papers
        ]
    finally:
        db.close()


@router.get("/{paper_id}")
def get_question_paper(paper_id: int):
    """
    Retrieve a specific question paper by ID.
    """
    db = SessionLocal()
    try:
        paper = db.query(QuestionPaper).filter(QuestionPaper.id == paper_id).first()
        if not paper:
            raise HTTPException(status_code=404, detail="Question paper not found.")
        return paper.paper_data
    finally:
        db.close()
