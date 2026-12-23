from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.ai.chat_service import ChatService, get_chat_service
from app.ai.knowledge_base import knowledge_base_status
from app.ai.memory.service import ConversationMemoryService
from app.ai.internal_docs import internal_docs_status
from app.ai.rag.ingest import (
    IngestError,
    ingest_all_assistant_corpora,
    ingest_internal_docs,
    ingest_knowledge_base,
)
from app.ai.rag.status import rag_status
from app.ai.agent.pending import get_pending_action
from app.ai.schemas import (
    AssistantChatRequest,
    AssistantConversationData,
    AssistantStoredMessage,
    parse_pending_action,
)
from app.core.config import settings
from app.core.deps import get_current_user, get_db, require_admin
from app.core.exceptions import AppException, ServiceUnavailableError
from app.core.responses import success_response
from app.models.user import User

router = APIRouter(prefix="/assistant", tags=["assistant"])


def get_memory_service(db: Session = Depends(get_db)) -> ConversationMemoryService:
    return ConversationMemoryService(db)


def _memory_schema_ready(db: Session) -> bool:
    try:
        db.execute(text("SELECT 1 FROM assistant_conversations LIMIT 1"))
        return True
    except Exception:
        return False


@router.get("/health")
def assistant_health(db: Session = Depends(get_db)) -> dict:
    kb = knowledge_base_status()
    rag = rag_status()
    schema_ready = _memory_schema_ready(db)
    return success_response(
        {
            "status": "ok",
            "phase": "agent",
            "orchestrator": "langgraph",
            "memory": {
                "schemaReady": schema_ready,
                "summarize_over": settings.assistant_memory_summarize_over,
                "keep_recent": settings.assistant_memory_keep_recent,
            },
            "mcp": {
                "ticket_lookup": True,
                "ticket_writes_confirm": [
                    "create_ticket",
                    "update_status",
                    "update_description",
                    "assign_ticket",
                ],
            },
            "knowledge_base": kb,
            "internal_docs": internal_docs_status(),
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


@router.get("/conversation")
def get_assistant_conversation(
    conversation_id: UUID | None = Query(default=None, alias="conversationId"),
    current_user: User = Depends(get_current_user),
    memory: ConversationMemoryService = Depends(get_memory_service),
) -> dict:
    conversation = memory.resolve_conversation(current_user, conversation_id)
    messages = memory.list_messages(conversation.id)
    pending_raw = get_pending_action(conversation)
    pending = parse_pending_action(pending_raw)
    data = AssistantConversationData(
        conversation_id=conversation.id,
        messages=[
            AssistantStoredMessage(
                id=message.id,
                role=message.role.value,
                content=message.content,
                created_at=message.created_at,
            )
            for message in messages
        ],
        pending_action=pending,
    )
    return success_response(data.model_dump(by_alias=True))


@router.post("/conversation/reset")
def reset_assistant_conversation(
    current_user: User = Depends(get_current_user),
    memory: ConversationMemoryService = Depends(get_memory_service),
) -> dict:
    conversation = memory.start_new_conversation(current_user)
    return success_response({"conversationId": str(conversation.id)})


@router.post("/chat")
def assistant_chat(
    payload: AssistantChatRequest,
    current_user: User = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service),
) -> dict:
    result = chat_service.chat(
        current_user,
        payload.message,
        conversation_id=payload.conversation_id,
        confirm_action_id=payload.confirm_action_id,
        cancel_pending=payload.cancel_pending_action,
        rag_scope=payload.rag_scope,
    )
    return success_response(result.model_dump(by_alias=True))


@router.post("/ingest")
def assistant_ingest(_admin: User = Depends(require_admin)) -> dict:
    if not settings.llm_configured:
        raise ServiceUnavailableError("LLM_API_KEY is required to generate embeddings for ingest.")
    if not settings.chroma_configured:
        raise ServiceUnavailableError("Set CHROMA_HOST to use RAG ingest.")
    try:
        stats = ingest_all_assistant_corpora()
    except IngestError as exc:
        raise AppException(
            status_code=502,
            code="INGEST_ERROR",
            message=str(exc),
        ) from exc
    return success_response(stats)


@router.post("/ingest/internal")
def assistant_ingest_internal(_admin: User = Depends(require_admin)) -> dict:
    if not settings.llm_configured:
        raise ServiceUnavailableError("LLM_API_KEY is required to generate embeddings for ingest.")
    if not settings.chroma_configured:
        raise ServiceUnavailableError("Set CHROMA_HOST to use RAG ingest.")
    try:
        stats = ingest_internal_docs()
    except IngestError as exc:
        raise AppException(
            status_code=502,
            code="INGEST_ERROR",
            message=str(exc),
        ) from exc
    return success_response(stats)