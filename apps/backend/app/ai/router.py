from fastapi import APIRouter, Depends

from app.ai.chat_service import ChatService, get_chat_service
from app.ai.knowledge_base import knowledge_base_status
from app.ai.schemas import AssistantChatRequest
from app.core.config import settings
from app.core.deps import get_current_user
from app.core.responses import success_response
from app.models.user import User

router = APIRouter(prefix="/assistant", tags=["assistant"])


@router.get("/health")
def assistant_health() -> dict:
    kb = knowledge_base_status()
    return success_response(
        {
            "status": "ok",
            "phase": "llm",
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


@router.post("/chat")
def assistant_chat(
    payload: AssistantChatRequest,
    current_user: User = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service),
) -> dict:
    result = chat_service.chat(current_user, payload.message)
    return success_response(result.model_dump())
