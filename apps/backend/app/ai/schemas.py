from typing import Literal

from pydantic import BaseModel, Field


class AssistantChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=8000)


class AssistantCitation(BaseModel):
    source: str
    excerpt: str = Field(max_length=500)
    """Where this citation came from; only RAG/MCP responses should include citations."""
    origin: Literal["rag", "mcp"] = "rag"


class AssistantChatData(BaseModel):
    reply: str
    model: str
    provider: str
    citations: list[AssistantCitation] = Field(default_factory=list)
    tool_status: list[str] = Field(default_factory=list)


class AssistantIngestData(BaseModel):
    documents: int
    chunks: int
