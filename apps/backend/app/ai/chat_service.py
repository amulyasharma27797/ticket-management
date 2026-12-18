from app.ai.llm import LLMRequestError, build_llm_client
from app.ai.prompts import SYSTEM_PROMPT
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

        try:
            client = build_llm_client()
            reply = client.complete(
                [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": message},
                ]
            )
        except LLMRequestError as exc:
            raise AppException(
                status_code=502,
                code="LLM_ERROR",
                message="The assistant could not reach the language model. Try again later.",
            ) from exc

        return AssistantChatData(
            reply=reply,
            model=settings.llm_model,
            provider=settings.llm_provider,
        )


def get_chat_service() -> ChatService:
    return ChatService()
