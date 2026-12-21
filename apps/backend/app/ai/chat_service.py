from fastapi import Depends
from sqlalchemy.orm import Session

from app.ai.llm import LLMRequestError, build_llm_client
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

    def chat(self, user: User, message: str) -> AssistantChatData:
        if not settings.llm_configured:
            raise ServiceUnavailableError(
                "Assistant LLM is not configured. Set LLM_API_KEY in the environment."
            )

        tool_results = run_ticket_lookups(self._tickets, user, message)
        tool_status = [tool_status_line(r) for r in tool_results]
        ticket_tool_context = format_ticket_tool_context(tool_results)

        rag_ready = rag_status()["ready"]
        retrieved = retrieve_context(message) if rag_ready else []
        context_block = format_context_block(retrieved) if retrieved else None

        try:
            client = build_llm_client()
            reply = client.complete(
                [
                    {
                        "role": "system",
                        "content": build_system_prompt(
                            context_block,
                            ticket_tool_context=ticket_tool_context,
                        ),
                    },
                    {"role": "user", "content": message},
                ]
            )
        except LLMRequestError as exc:
            raise AppException(
                status_code=502,
                code="LLM_ERROR",
                message="The assistant could not reach the language model. Try again later.",
            ) from exc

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
        )


def get_chat_service(db: Session = Depends(get_db)) -> ChatService:
    return ChatService(db)