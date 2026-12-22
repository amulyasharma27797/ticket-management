import json

from app.ai.mcp.tools import TicketToolOutcome, TicketToolResult


def format_ticket_tool_context(results: list[TicketToolResult]) -> str | None:
    if not results:
        return None

    blocks: list[str] = []
    for result in results:
        if result.outcome == TicketToolOutcome.OK and result.ticket is not None:
            payload = {
                "display_id": result.display_id,
                "id": str(result.ticket.id),
                "title": result.ticket.title,
                "status": result.ticket.status.value,
                "priority": result.ticket.priority.value,
                "assigned_to_id": (
                    str(result.ticket.assigned_to_id) if result.ticket.assigned_to_id else None
                ),
                "assigned_to_name": result.ticket.assigned_to_name,
                "description_excerpt": result.ticket.description[:400],
            }
            blocks.append(json.dumps(payload, ensure_ascii=False))
        else:
            blocks.append(
                json.dumps(
                    {
                        "display_id": result.display_id,
                        "lookup": result.ref,
                        "outcome": result.outcome.value,
                        "detail": result.detail,
                    },
                    ensure_ascii=False,
                )
            )

    return "## Live ticket tool results (authorized for this user)\n\n" + "\n".join(blocks)