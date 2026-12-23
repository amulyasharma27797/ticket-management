from uuid import UUID

from fastapi import Depends
from sqlalchemy.orm import Session

from app.ai.agent.graph import get_chaser_graph
from app.ai.agent.pending import get_pending_action
from app.ai.agent.runtime import AgentRuntime
from app.ai.llm import LLMRequestError, build_llm_client
from app.ai.memory.service import ConversationMemoryService
from app.ai.rag.corpus import INTERNAL_CORPUS, normalize_corpus
from app.ai.schemas import AssistantChatData, AssistantCitation, RagScope, parse_pending_action
from app.core.exceptions import ForbiddenError
from app.models.enums import UserRole
from app.core.config import settings
from app.core.deps import get_db
from app.core.exceptions import AppException, ServiceUnavailableError
from app.models.user import User
from app.services.ticket_service import TicketService


class ChatService:
    def __init__(self, db: Session) -> None:
        self._db = db
        self._tickets = TicketService(db)
        self._memory = ConversationMemoryService(db)

    def chat(
        self,
        user: User,
        message: str,
        *,
        conversation_id: UUID | None = None,
        confirm_action_id: UUID | None = None,
        cancel_pending: bool = False,
        rag_scope: RagScope = "support",
    ) -> AssistantChatData:
        corpus = normalize_corpus(rag_scope)
        if corpus == INTERNAL_CORPUS and user.role != UserRole.ADMIN:
            raise ForbiddenError("Admin access required for internal Chaser docs chat.")

        if not settings.llm_configured:
            raise ServiceUnavailableError(
                "Assistant LLM is not configured. Set LLM_API_KEY in the environment."
            )

        conversation = self._memory.resolve_conversation(user, conversation_id)

        try:
            client = build_llm_client()
            runtime = AgentRuntime(
                db=self._db,
                user=user,
                tickets=self._tickets,
                memory=self._memory,
                conversation=conversation,
                client=client,
            )
            result = get_chaser_graph().invoke(
                {
                    "message": message,
                    "confirm_action_id": str(confirm_action_id) if confirm_action_id else None,
                    "cancel_pending": cancel_pending,
                    "rag_corpus": corpus,
                },
                config={"configurable": {"runtime": runtime}},
            )
        except LLMRequestError as exc:
            raise AppException(
                status_code=502,
                code="LLM_ERROR",
                message="The assistant could not reach the language model. Try again later.",
            ) from exc

        reply = str(result.get("reply") or "").strip()
        if not reply:
            reply = "I couldn't produce a reply for that. Please try rephrasing."

        user_turn = message.strip() or "(confirmed action)"
        self._memory.record_turn(
            conversation.id,
            user_message=user_turn,
            assistant_message=reply,
        )

        citations = [AssistantCitation.model_validate(c) for c in result.get("citations") or []]
        pending_raw = result.get("pending_action") if "pending_action" in result else None
        if pending_raw is None and not cancel_pending and not confirm_action_id:
            pending_raw = get_pending_action(conversation)
        pending_action = parse_pending_action(pending_raw)

        return AssistantChatData(
            reply=reply,
            model=settings.llm_model,
            provider=settings.llm_provider,
            citations=citations,
            tool_status=list(result.get("tool_status") or []),
            conversation_id=conversation.id,
            pending_action=pending_action,
            route=str(result.get("route") or "") or None,
        )


def get_chat_service(db: Session = Depends(get_db)) -> ChatService:
    return ChatService(db)