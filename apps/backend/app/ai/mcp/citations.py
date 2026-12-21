from app.ai.mcp.tools import TicketToolOutcome, TicketToolResult
from app.ai.schemas import AssistantCitation


def ticket_tool_citation(result: TicketToolResult) -> AssistantCitation | None:
    if result.outcome != TicketToolOutcome.OK or result.ticket is None:
        return None
    ticket = result.ticket
    excerpt = (
        f"Status: {ticket.status.value}. Priority: {ticket.priority.value}. "
        f"{ticket.title.strip()}"
    )
    if len(excerpt) > 500:
        excerpt = excerpt[:497].rstrip() + "…"
    return AssistantCitation(
        source=result.display_id,
        excerpt=excerpt,
        origin="mcp",
    )