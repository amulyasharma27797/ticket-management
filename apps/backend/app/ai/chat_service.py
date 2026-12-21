from app.ai.llm import LLMRequestError, build_llm_client
from app.ai.prompts import build_system_prompt
from app.ai.rag.retrieve import format_context_block, retrieve_context
from app.ai.rag.status import rag_status
from app.ai.rag.citations import to_assistant_citation
from app.ai.schemas import AssistantChatData
from app.core.config import settings
from app.core.exceptions import AppException, ServiceUnavailableError
from app.models.user import User


class ChatService:
    def chat(self, _user: User, message: str) -> AssistantChatData:
        if not settings.llm_configured:
            raise ServiceUnavailableError(
                "Assistant LLM is not configured. Set LLM_API_KEY in the environment."
            )

        rag_ready = rag_status()["ready"]
        retrieved = retrieve_context(message) if rag_ready else []
        context_block = format_context_block(retrieved) if retrieved else None

        try:
            client = build_llm_client()
            reply = client.complete(
                [
                    {"role": "system", "content": build_system_prompt(context_block)},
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

        return AssistantChatData(
            reply=reply,
            model=settings.llm_model,
            provider=settings.llm_provider,
            citations=citations,
        )


def get_chat_service() -> ChatService:
    return ChatService()
