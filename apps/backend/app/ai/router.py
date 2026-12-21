from fastapi import APIRouter, Depends

from app.ai.chat_service import ChatService, get_chat_service
from app.ai.knowledge_base import knowledge_base_status
from app.ai.rag.ingest import IngestError, ingest_knowledge_base
from app.ai.rag.status import rag_status
from app.ai.schemas import AssistantChatRequest
from app.core.config import settings
from app.core.deps import get_current_user, require_admin
from app.core.exceptions import AppException, ServiceUnavailableError
from app.core.responses import success_response
from app.models.user import User

router = APIRouter(prefix="/assistant", tags=["assistant"])


@router.get("/health")
def assistant_health() -> dict:
    kb = knowledge_base_status()
    rag = rag_status()
    return success_response(
        {
            "status": "ok",
            "phase": "mcp",
            "mcp": {"ticket_lookup": True},
            "knowledge_base": kb,
            "llm": {
                "provider": settings.llm_provider,
                "model": settings.llm_model,
                "configured": settings.llm_configured,
            },
            "rag": rag,
            "chroma": {
                "configured": settings.chroma_configured,
                "url": settings.chroma_url or None,
            },
        }
    )


@router.post("/chat")
def assistant_chat(
    payload: AssistantChatRequest,
    current_user: User = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service),
) -> dict:
    result = chat_service.chat(current_user, payload.message)
    return success_response(result.model_dump())


@router.post("/ingest")
def assistant_ingest(_admin: User = Depends(require_admin)) -> dict:
    if not settings.llm_configured:
        raise ServiceUnavailableError("LLM_API_KEY is required to generate embeddings for ingest.")
    if not settings.chroma_configured:
        raise ServiceUnavailableError("Set CHROMA_HOST to use RAG ingest.")
    try:
        stats = ingest_knowledge_base()
    except IngestError as exc:
        raise AppException(
            status_code=502,
            code="INGEST_ERROR",
            message=str(exc),
        ) from exc
    return success_response(stats)
