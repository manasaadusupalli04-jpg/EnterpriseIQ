from fastapi import APIRouter, HTTPException

from backend.core.config import settings
from backend.models.chat import ChatRequest
from backend.services.rag_service import rag_service


router = APIRouter(prefix="/api", tags=["Chat"])


@router.post("/chat")
async def chat(request: ChatRequest):
    try:
        result = await rag_service.answer_question(
            request.message
        )

        return {
            "response": result["answer"],
            "sources": result["sources"],
            "model": settings.OLLAMA_MODEL,
        }

    except RuntimeError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error),
        ) from error