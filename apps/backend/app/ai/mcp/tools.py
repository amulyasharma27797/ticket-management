from dataclasses import dataclass
from enum import Enum
from uuid import UUID

from app.ai.mcp.refs import (
    extract_ticket_lookup_tokens,
    message_requests_ticket_lookup,
    normalize_ticket_display_ref,
    parse_uuid,
)
from app.utils.ticket_display import ticket_display_id
from app.core.exceptions import ForbiddenError, NotFoundError
from app.models.user import User
from app.schemas.ticket import TicketResponse
from app.services.ticket_service import TicketService

_MAX_LOOKUPS_PER_TURN = 3


class TicketToolOutcome(str, Enum):
    OK = "ok"
    NOT_FOUND = "not_found"
    FORBIDDEN = "forbidden"


@dataclass(frozen=True)
class TicketToolResult:
    ref: str
    display_id: str
    outcome: TicketToolOutcome
    ticket: TicketResponse | None
    detail: str


def run_ticket_lookups(
    ticket_service: TicketService,
    user: User,
    message: str,
) -> list[TicketToolResult]:
    if not message_requests_ticket_lookup(message):
        return []

    tokens = extract_ticket_lookup_tokens(message)[:_MAX_LOOKUPS_PER_TURN]
    if not tokens and message_requests_ticket_lookup(message):
        # Mentioned "ticket" without a parseable id — no tool fire
        return []

    results: list[TicketToolResult] = []
    for token in tokens:
        results.append(_lookup_one(ticket_service, user, token))
    return results


def _lookup_one(ticket_service: TicketService, user: User, token: str) -> TicketToolResult:
    display_hint = token.upper() if token.upper().startswith("TCK-") else token
    ticket_id = resolve_ticket_id(ticket_service, user, token)
    if ticket_id is None:
        return TicketToolResult(
            ref=token,
            display_id=display_hint if display_hint.startswith("TCK-") else token,
            outcome=TicketToolOutcome.NOT_FOUND,
            ticket=None,
            detail="No ticket matched that reference for your account.",
        )

    try:
        ticket = ticket_service.get_ticket(user, ticket_id)
    except NotFoundError:
        return TicketToolResult(
            ref=token,
            display_id=ticket_display_id(ticket_id),
            outcome=TicketToolOutcome.NOT_FOUND,
            ticket=None,
            detail="Ticket not found.",
        )
    except ForbiddenError:
        return TicketToolResult(
            ref=token,
            display_id=ticket_display_id(ticket_id),
            outcome=TicketToolOutcome.FORBIDDEN,
            ticket=None,
            detail="You are not allowed to view this ticket.",
        )

    display_id = ticket_display_id(ticket_id)
    return TicketToolResult(
        ref=token,
        display_id=display_id,
        outcome=TicketToolOutcome.OK,
        ticket=ticket,
        detail=f"{ticket.status.value} · {ticket.priority.value} priority",
    )


def resolve_ticket_id(ticket_service: TicketService, user: User, token: str) -> UUID | None:
    as_uuid = parse_uuid(token)
    if as_uuid is not None:
        return as_uuid

    display = normalize_ticket_display_ref(token)
    if not display.upper().startswith("TCK-"):
        return None
    display = display.upper()

    tickets, _total = ticket_service.tickets.list_visible(user, limit=500, offset=0)
    for ticket in tickets:
        if ticket_display_id(ticket.id) == display:
            return ticket.id
    return None


def tool_status_line(result: TicketToolResult) -> str:
    if result.outcome == TicketToolOutcome.OK and result.ticket is not None:
        title = result.ticket.title.strip()
        short = title if len(title) <= 48 else f"{title[:45].rstrip()}…"
        assignee = result.ticket.assigned_to_name or "unassigned"
        return (
            f"Looked up {result.display_id} — {result.ticket.status.value}, "
            f"{result.ticket.priority.value} priority, assignee: {assignee} · {short}"
        )
    if result.outcome == TicketToolOutcome.FORBIDDEN:
        return f"{result.display_id} — not allowed for your account"
    return f"{result.display_id} — not found"