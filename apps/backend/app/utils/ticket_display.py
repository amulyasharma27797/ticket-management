from uuid import UUID


def ticket_display_id(ticket_id: UUID) -> str:
    """Stable human-friendly ref (Chaser MCP + UI). Not stored in the database."""
    return f"TCK-{1000 + (ticket_id.int % 9000)}"