from fastapi import APIRouter

from app.ai.knowledge_base import knowledge_base_status
from app.core.config import settings
from app.core.responses import success_response

router = APIRouter(prefix="/assistant", tags=["assistant"])


@router.get("/health")
def assistant_health() -> dict:
    kb = knowledge_base_status()
    return success_response(
        {
            "status": "ok",
            "phase": "scaffold",
            "knowledge_base": kb,
            "llm": {
                "provider": settings.llm_provider,
                "model": settings.llm_model,
                "configured": settings.llm_configured,
            },
            "chroma": {
                "configured": settings.chroma_configured,
                "url": settings.chroma_url or None,
            },
        }
    )
