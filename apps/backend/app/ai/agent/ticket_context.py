from uuid import UUID

from app.ai.memory.service import ConversationMemoryService
from app.ai.mcp.refs import clean_ticket_ref_value, extract_ticket_lookup_tokens, normalize_ticket_display_ref


def ticket_ref_from_conversation(
    memory: ConversationMemoryService,
    conversation_id: UUID,
    *,
    skip_last: int = 0,
) -> str | None:
    """Most recent ticket ref mentioned in stored turns (newest first)."""
    messages = memory.list_messages(conversation_id)
    if skip_last > 0:
        messages = messages[:-skip_last]
    for msg in reversed(messages):
        tokens = extract_ticket_lookup_tokens(msg.content)
        if tokens:
            return tokens[0]
    return None


def resolve_ticket_ref(
    *,
    explicit_ref: object | None,
    message: str,
    memory: ConversationMemoryService,
    conversation_id: UUID,
) -> str | None:
    cleaned = clean_ticket_ref_value(explicit_ref)
    if cleaned:
        return normalize_ticket_display_ref(cleaned)

    from_message = extract_ticket_lookup_tokens(message)
    if from_message:
        return from_message[0]

    return ticket_ref_from_conversation(memory, conversation_id)