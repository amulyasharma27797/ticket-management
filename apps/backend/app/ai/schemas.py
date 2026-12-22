from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class AssistantChatRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    message: str = Field(min_length=1, max_length=8000)
    conversation_id: UUID | None = Field(default=None, alias="conversationId")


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


class AssistantStoredMessage(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: UUID
    role: Literal["user", "assistant"]
    content: str
    created_at: datetime = Field(serialization_alias="createdAt")


class AssistantConversationData(BaseModel):
    conversation_id: UUID = Field(serialization_alias="conversationId")
    messages: list[AssistantStoredMessage] = Field(default_factory=list)


class AssistantIngestData(BaseModel):
    documents: int
    chunks: int
