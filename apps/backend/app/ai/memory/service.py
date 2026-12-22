from uuid import UUID

from sqlalchemy.orm import Session

from app.ai.llm import LLMClient
from app.ai.memory.summarize import format_transcript, summarize_transcript
from app.core.config import settings
from app.models.assistant_conversation import AssistantConversation, AssistantMessage
from app.models.enums import AssistantMessageRole
from app.models.user import User
from app.repositories.assistant_memory_repository import AssistantMemoryRepository


class ConversationMemoryService:
    def __init__(self, db: Session) -> None:
        self._repo = AssistantMemoryRepository(db)

    def resolve_conversation(
        self, user: User, conversation_id: UUID | None
    ) -> AssistantConversation:
        if conversation_id is not None:
            conversation = self._repo.get_conversation(conversation_id, user.id)
            if conversation is not None:
                return conversation
            # Stale client id (reset DB, cleared thread, other device) — fall back safely.
        existing = self._repo.latest_conversation_for_user(user.id)
        if existing is not None:
            return existing
        return self._repo.create_conversation(user.id)

    def start_new_conversation(self, user: User) -> AssistantConversation:
        return self._repo.create_conversation(user.id)

    def list_messages(self, conversation_id: UUID) -> list[AssistantMessage]:
        return self._repo.list_messages(conversation_id)

    def maybe_compress_history(
        self, conversation: AssistantConversation, client: LLMClient
    ) -> list[AssistantMessage]:
        messages = self._repo.list_messages(conversation.id)
        limit = settings.assistant_memory_summarize_over
        keep = settings.assistant_memory_keep_recent
        if len(messages) <= limit:
            return messages

        to_summarize = messages[: -keep]
        recent = messages[-keep:]
        transcript = format_transcript(to_summarize)
        summary = summarize_transcript(client, transcript, existing_summary=conversation.summary)
        self._repo.update_summary(conversation, summary)
        self._repo.delete_messages([msg.id for msg in to_summarize])
        return recent

    def build_llm_turns(self, messages: list[AssistantMessage]) -> list[dict[str, str]]:
        turns: list[dict[str, str]] = []
        for msg in messages:
            role = "user" if msg.role == AssistantMessageRole.USER else "assistant"
            turns.append({"role": role, "content": msg.content})
        return turns

    def record_turn(
        self,
        conversation_id: UUID,
        *,
        user_message: str,
        assistant_message: str,
    ) -> None:
        self._repo.append_message(
            conversation_id, role=AssistantMessageRole.USER, content=user_message
        )
        self._repo.append_message(
            conversation_id, role=AssistantMessageRole.ASSISTANT, content=assistant_message
        )