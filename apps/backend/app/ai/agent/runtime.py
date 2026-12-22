from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.ai.llm import LLMClient
from app.ai.memory.service import ConversationMemoryService
from app.models.assistant_conversation import AssistantConversation
from app.models.user import User
from app.services.ticket_service import TicketService


@dataclass
class AgentRuntime:
    db: Session
    user: User
    tickets: TicketService
    memory: ConversationMemoryService
    conversation: AssistantConversation
    client: LLMClient