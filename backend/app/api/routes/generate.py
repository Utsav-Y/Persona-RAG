import traceback
from fastapi import APIRouter, HTTPException
from app.models.schemas import GenerateRequest
from app.core.pipeline import run_generation_pipeline

router = APIRouter()

@router.post("")
@router.post("/")
async def start_generation(request: GenerateRequest):
    """
    Runs the full RAG generation pipeline synchronously and returns the complete result.
    """
    try:
        result = await run_generation_pipeline(
            topic=request.topic,
            persona_id=request.persona_id,
            platforms=request.platforms,
            retrieval_mode=request.retrieval_mode
        )
        # Attach a top-level status for the frontend
        result["status"] = "completed"
        return result
    except Exception as e:
        tb = traceback.format_exc()
        print(f"[Generate Error]\n{tb}")
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}")
