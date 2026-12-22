from uuid import UUID

from fastapi import Depends
from sqlalchemy.orm import Session

from app.ai.llm import LLMRequestError, build_llm_client
from app.ai.memory.service import ConversationMemoryService
from app.ai.mcp.citations import ticket_tool_citation
from app.ai.mcp.context import format_ticket_tool_context
from app.ai.mcp.tools import run_ticket_lookups, tool_status_line
from app.ai.prompts import build_system_prompt
from app.ai.rag.citations import to_assistant_citation
from app.ai.rag.retrieve import format_context_block, retrieve_context
from app.ai.rag.status import rag_status
from app.ai.schemas import AssistantChatData
from app.core.config import settings
from app.core.deps import get_db
from app.core.exceptions import AppException, ServiceUnavailableError
from app.models.user import User
from app.services.ticket_service import TicketService


class ChatService:
    def __init__(self, db: Session) -> None:
        self._tickets = TicketService(db)
        self._memory = ConversationMemoryService(db)

    def chat(
        self,
        user: User,
        message: str,
        *,
        conversation_id: UUID | None = None,
    ) -> AssistantChatData:
        if not settings.llm_configured:
            raise ServiceUnavailableError(
                "Assistant LLM is not configured. Set LLM_API_KEY in the environment."
            )

        conversation = self._memory.resolve_conversation(user, conversation_id)

        tool_results = run_ticket_lookups(self._tickets, user, message)
        tool_status = [tool_status_line(r) for r in tool_results]
        ticket_tool_context = format_ticket_tool_context(tool_results)

        rag_ready = rag_status()["ready"]
        retrieved = retrieve_context(message) if rag_ready else []
        context_block = format_context_block(retrieved) if retrieved else None

        try:
            client = build_llm_client()
            prior_messages = self._memory.maybe_compress_history(conversation, client)
            history_turns = self._memory.build_llm_turns(prior_messages)
            llm_messages: list[dict[str, str]] = [
                {
                    "role": "system",
                    "content": build_system_prompt(
                        context_block,
                        ticket_tool_context=ticket_tool_context,
                        conversation_memory=conversation.summary,
                    ),
                },
                *history_turns,
                {"role": "user", "content": message},
            ]
            reply = client.complete(llm_messages)
        except LLMRequestError as exc:
            raise AppException(
                status_code=502,
                code="LLM_ERROR",
                message="The assistant could not reach the language model. Try again later.",
            ) from exc

        self._memory.record_turn(
            conversation.id,
            user_message=message,
            assistant_message=reply,
        )

        citations = (
            [
                to_assistant_citation(chunk, origin="rag")
                for chunk in retrieved[: settings.rag_top_k]
            ]
            if retrieved
            else []
        )
        for result in tool_results:
            mcp_citation = ticket_tool_citation(result)
            if mcp_citation is not None:
                citations.append(mcp_citation)

        return AssistantChatData(
            reply=reply,
            model=settings.llm_model,
            provider=settings.llm_provider,
            citations=citations,
            tool_status=tool_status,
            conversation_id=conversation.id,
        )


def get_chat_service(db: Session = Depends(get_db)) -> ChatService:
    return ChatService(db)