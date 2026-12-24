import json
from dataclasses import dataclass
from uuid import UUID

from sqlalchemy.orm import Session

from app.ai.agent.assignee import resolve_assignee_by_name
from app.models.user import User
from app.schemas.ticket import TicketResponse
from app.services.ticket_service import TicketService

_LIST_LIMIT = 25


@dataclass(frozen=True)
class TicketListToolResult:
    scope: str
    subject_user_id: UUID
    subject_name: str
    tickets: list[TicketResponse]
    total: int
    detail: str


def run_ticket_list(
    ticket_service: TicketService,
    db: Session,
    user: User,
    *,
    scope: str,
    user_hint: str | None,
) -> TicketListToolResult:
    subject = user
    if user_hint and user_hint.strip():
        resolved, err = resolve_assignee_by_name(db, user_hint.strip())
        if err or resolved is None:
            return TicketListToolResult(
                scope=scope,
                subject_user_id=user.id,
                subject_name=user.name,
                tickets=[],
                total=0,
                detail=err or "Could not resolve that user.",
            )
        subject = resolved
    elif scope in {"created_by", "assigned_to", "involving"}:
        subject = user

    normalized_scope = scope
    if scope == "created_by_me":
        normalized_scope = "created_by"
        subject = user
    elif scope == "assigned_to_me":
        normalized_scope = "assigned_to"
        subject = user

    tickets, total = ticket_service.list_tickets_scoped(
        user,
        scope=normalized_scope,
        subject_user_id=subject.id,
        limit=_LIST_LIMIT,
    )
    label = _scope_label(normalized_scope, subject.name, user)
    if total == 0:
        detail = f"No tickets found for {label}."
    elif total > len(tickets):
        detail = f"Showing {len(tickets)} of {total} tickets for {label}."
    else:
        detail = f"{total} ticket(s) for {label}."

    return TicketListToolResult(
        scope=normalized_scope,
        subject_user_id=subject.id,
        subject_name=subject.name,
        tickets=tickets,
        total=total,
        detail=detail,
    )


def _scope_label(scope: str, subject_name: str, current: User) -> str:
    if scope == "created_by":
        return "tickets you created" if subject_name == current.name else f"tickets created by {subject_name}"
    if scope == "assigned_to":
        return "tickets assigned to you" if subject_name == current.name else f"tickets assigned to {subject_name}"
    return (
        "tickets you created or are assigned to"
        if subject_name == current.name
        else f"tickets involving {subject_name} (created or assigned)"
    )


def format_ticket_list_context(result: TicketListToolResult) -> str:
    rows = []
    for ticket in result.tickets:
        rows.append(
            {
                "display_id": ticket.display_id,
                "title": ticket.title,
                "status": ticket.status.value,
                "priority": ticket.priority.value,
                "assigned_to_name": ticket.assigned_to_name,
                "created_by_id": str(ticket.created_by_id),
            }
        )
    payload = {
        "list_scope": result.scope,
        "subject_name": result.subject_name,
        "total": result.total,
        "shown": len(result.tickets),
        "tickets": rows,
    }
    return "## Live ticket list (authorized for this user)\n\n" + json.dumps(payload, ensure_ascii=False)


def ticket_list_status_line(result: TicketListToolResult) -> str:
    if not result.tickets:
        return f"Ticket list — {result.detail}"
    ids = ", ".join(t.display_id for t in result.tickets[:8])
    suffix = "…" if len(result.tickets) > 8 else ""
    return f"Ticket list — {result.detail} IDs: {ids}{suffix}"
