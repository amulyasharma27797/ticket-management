from datetime import datetime
from typing import Annotated, Literal, Union
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, TypeAdapter, model_validator


RagScope = Literal["support", "internal"]


class AssistantChatRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    message: str = Field(default="", max_length=8000)
    conversation_id: UUID | None = Field(default=None, alias="conversationId")
    confirm_action_id: UUID | None = Field(default=None, alias="confirmActionId")
    cancel_pending_action: bool = Field(default=False, alias="cancelPendingAction")
    rag_scope: RagScope = Field(default="support", alias="ragScope")

    @model_validator(mode="after")
    def require_turn_or_action(self) -> "AssistantChatRequest":
        if (
            not self.message.strip()
            and self.confirm_action_id is None
            and not self.cancel_pending_action
        ):
            raise ValueError("message, confirmActionId, or cancelPendingAction is required")
        return self


class PendingCreateTicket(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    action_id: str = Field(alias="actionId")
    kind: Literal["create_ticket"] = "create_ticket"
    title: str
    description: str
    priority: str
    assignee_id: str = Field(alias="assigneeId")
    assignee_name: str = Field(alias="assigneeName")


class PendingUpdateStatus(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    action_id: str = Field(alias="actionId")
    kind: Literal["update_status"] = "update_status"
    ticket_id: str = Field(alias="ticketId")
    ticket_display_id: str = Field(alias="ticketDisplayId")
    ticket_title: str = Field(alias="ticketTitle")
    current_status: str = Field(alias="currentStatus")
    new_status: str = Field(alias="newStatus")


class PendingUpdateDescription(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    action_id: str = Field(alias="actionId")
    kind: Literal["update_description"] = "update_description"
    ticket_id: str = Field(alias="ticketId")
    ticket_display_id: str = Field(alias="ticketDisplayId")
    ticket_title: str = Field(alias="ticketTitle")
    new_description: str = Field(alias="newDescription")


class PendingAssignTicket(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    action_id: str = Field(alias="actionId")
    kind: Literal["assign_ticket"] = "assign_ticket"
    ticket_id: str = Field(alias="ticketId")
    ticket_display_id: str = Field(alias="ticketDisplayId")
    ticket_title: str = Field(alias="ticketTitle")
    assignee_id: str = Field(alias="assigneeId")
    assignee_name: str = Field(alias="assigneeName")


AssistantPendingAction = Annotated[
    Union[PendingCreateTicket, PendingUpdateStatus, PendingUpdateDescription, PendingAssignTicket],
    Field(discriminator="kind"),
]

PENDING_ACTION_ADAPTER: TypeAdapter[AssistantPendingAction] = TypeAdapter(AssistantPendingAction)


def parse_pending_action(raw: object | None) -> AssistantPendingAction | None:
    if raw is None:
        return None
    return PENDING_ACTION_ADAPTER.validate_python(raw)


class AssistantCitation(BaseModel):
    source: str
    excerpt: str = Field(max_length=500)
    """Where this citation came from; only RAG/MCP responses should include citations."""
    origin: Literal["rag", "mcp"] = "rag"


class AssistantChatData(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    reply: str
    model: str
    provider: str
    citations: list[AssistantCitation] = Field(default_factory=list)
    tool_status: list[str] = Field(default_factory=list)
    conversation_id: UUID = Field(serialization_alias="conversationId")
    pending_action: AssistantPendingAction | None = Field(
        default=None, serialization_alias="pendingAction"
    )
    route: str | None = None


class AssistantStoredMessage(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: UUID
    role: Literal["user", "assistant"]
    content: str
    created_at: datetime = Field(serialization_alias="createdAt")


class AssistantConversationData(BaseModel):
    conversation_id: UUID = Field(serialization_alias="conversationId")
    messages: list[AssistantStoredMessage] = Field(default_factory=list)
    pending_action: AssistantPendingAction | None = Field(
        default=None, serialization_alias="pendingAction"
    )


class AssistantIngestData(BaseModel):
    documents: int
    chunks: int
