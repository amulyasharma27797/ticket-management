from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.assistant_conversation import AssistantConversation, AssistantMessage
from app.models.enums import AssistantMessageRole
class AssistantMemoryRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_conversation(self, conversation_id: UUID, user_id: UUID) -> AssistantConversation | None:
        stmt = select(AssistantConversation).where(
            AssistantConversation.id == conversation_id,
            AssistantConversation.user_id == user_id,
        )
        return self.db.scalar(stmt)

    def create_conversation(self, user_id: UUID) -> AssistantConversation:
        conversation = AssistantConversation(user_id=user_id)
        self.db.add(conversation)
        self.db.commit()
        self.db.refresh(conversation)
        return conversation

    def list_messages(self, conversation_id: UUID) -> list[AssistantMessage]:
        stmt = (
            select(AssistantMessage)
            .where(AssistantMessage.conversation_id == conversation_id)
            .order_by(AssistantMessage.created_at.asc())
        )
        return list(self.db.scalars(stmt))

    def message_count(self, conversation_id: UUID) -> int:
        stmt = (
            select(func.count())
            .select_from(AssistantMessage)
            .where(AssistantMessage.conversation_id == conversation_id)
        )
        return int(self.db.scalar(stmt) or 0)

    def append_message(
        self,
        conversation_id: UUID,
        *,
        role: AssistantMessageRole,
        content: str,
    ) -> AssistantMessage:
        message = AssistantMessage(
            conversation_id=conversation_id,
            role=role,
            content=content.strip(),
        )
        self.db.add(message)
        self.db.commit()
        self.db.refresh(message)
        return message

    def update_summary(self, conversation: AssistantConversation, summary: str) -> None:
        conversation.summary = summary.strip() or None
        self.db.add(conversation)
        self.db.commit()

    def delete_messages(self, message_ids: list[UUID]) -> None:
        if not message_ids:
            return
        for message_id in message_ids:
            message = self.db.get(AssistantMessage, message_id)
            if message is not None:
                self.db.delete(message)
        self.db.commit()

    def latest_conversation_for_user(self, user_id: UUID) -> AssistantConversation | None:
        stmt = (
            select(AssistantConversation)
            .where(AssistantConversation.user_id == user_id)
            .order_by(AssistantConversation.updated_at.desc())
            .limit(1)
        )
        return self.db.scalar(stmt)