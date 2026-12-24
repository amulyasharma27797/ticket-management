from typing import Any
from uuid import UUID

from app.ai.agent.assignee import assignee_uuid
from app.ai.agent.pending import PendingWriteKind
from app.ai.agent.runtime import AgentRuntime
from app.core.exceptions import AppException, ForbiddenError, InvalidStatusTransitionError
from app.models.enums import TicketStatus
from app.schemas.ticket import (
    TicketAssignRequest,
    TicketDescriptionUpdateRequest,
    TicketStatusUpdateRequest,
)


def execute_pending_action(rt: AgentRuntime, pending: dict[str, Any]) -> tuple[str, list[str], list[dict[str, Any]]]:
    kind = pending.get("kind")
    display = pending.get("ticketDisplayId") or ""

    try:
        if kind == PendingWriteKind.CREATE_TICKET.value:
            return _execute_create(rt, pending)
        if kind == PendingWriteKind.UPDATE_STATUS.value:
            return _execute_status(rt, pending)
        if kind == PendingWriteKind.UPDATE_DESCRIPTION.value:
            return _execute_description(rt, pending)
        if kind == PendingWriteKind.ASSIGN_TICKET.value:
            return _execute_assign(rt, pending)
        raise ValueError(f"Unsupported pending kind: {kind}")
    except ForbiddenError as exc:
        raise AppException(status_code=403, code="FORBIDDEN", message=str(exc)) from exc
    except InvalidStatusTransitionError as exc:
        display = pending.get("ticketDisplayId", "ticket")
        raise AppException(
            status_code=409,
            code="INVALID_TRANSITION",
            message=f"Cannot change {display} that way: {exc}",
        ) from exc


def _ticket_uuid(pending: dict[str, Any]) -> UUID:
    return UUID(str(pending["ticketId"]))


def _execute_create(rt: AgentRuntime, pending: dict[str, Any]) -> tuple[str, list[str], list[dict[str, Any]]]:
    from app.models.enums import TicketPriority
    from app.schemas.ticket import TicketCreateRequest

    priority = TicketPriority(pending["priority"])
    payload = TicketCreateRequest(
        title=pending["title"],
        description=pending["description"],
        priority=priority,
    )
    created = rt.tickets.create_ticket(rt.user, payload)
    assignee_id = pending.get("assigneeId")
    assignee_name = pending.get("assigneeName") or "assignee"
    if assignee_id:
        updated = rt.tickets.assign_ticket(
            rt.user,
            created.id,
            TicketAssignRequest(assigned_to_id=UUID(str(assignee_id))),
        )
        created = updated
    display = created.display_id
    reply = (
        f"Done — created **{display}**: {created.title} "
        f"({created.status.value}, {created.priority.value} priority, assignee **{assignee_name}**)."
    )
    return (
        reply,
        [f"Created {display} — {created.title}"],
        [
            {
                "source": display,
                "excerpt": f"Created: {created.title}. Status: {created.status.value}.",
                "origin": "mcp",
            }
        ],
    )


def _execute_status(rt: AgentRuntime, pending: dict[str, Any]) -> tuple[str, list[str], list[dict[str, Any]]]:
    ticket_id = _ticket_uuid(pending)
    new_status = TicketStatus(pending["newStatus"])
    updated = rt.tickets.update_status(
        rt.user,
        ticket_id,
        TicketStatusUpdateRequest(status=new_status),
    )
    display = pending.get("ticketDisplayId") or updated.display_id
    reply = f"Updated **{display}** status to **{updated.status.value}**."
    return (
        reply,
        [f"Status → {updated.status.value} for {display}"],
        [
            {
                "source": display,
                "excerpt": f"{updated.title}: status {updated.status.value}.",
                "origin": "mcp",
            }
        ],
    )


def _execute_description(
    rt: AgentRuntime, pending: dict[str, Any]
) -> tuple[str, list[str], list[dict[str, Any]]]:
    ticket_id = _ticket_uuid(pending)
    updated = rt.tickets.update_description(
        rt.user,
        ticket_id,
        TicketDescriptionUpdateRequest(description=pending["newDescription"]),
    )
    display = pending.get("ticketDisplayId") or updated.display_id
    reply = f"Updated the description on **{display}** ({updated.title})."
    return (
        reply,
        [f"Description updated for {display}"],
        [
            {
                "source": display,
                "excerpt": updated.description[:200],
                "origin": "mcp",
            }
        ],
    )


def _execute_assign(rt: AgentRuntime, pending: dict[str, Any]) -> tuple[str, list[str], list[dict[str, Any]]]:
    ticket_id = _ticket_uuid(pending)
    assignee_id = UUID(str(pending["assigneeId"]))
    updated = rt.tickets.assign_ticket(
        rt.user,
        ticket_id,
        TicketAssignRequest(assigned_to_id=assignee_id),
    )
    display = pending.get("ticketDisplayId") or updated.display_id
    assignee_name = pending.get("assigneeName", "assignee")
    reply = f"Assigned **{display}** to **{assignee_name}**."
    return (
        reply,
        [f"Assigned {display} → {assignee_name}"],
        [
            {
                "source": display,
                "excerpt": f"{updated.title} assigned to {assignee_name}.",
                "origin": "mcp",
            }
        ],
    )
