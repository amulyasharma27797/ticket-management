import uuid
from enum import StrEnum
from typing import Any

from sqlalchemy.orm import Session

from app.models.assistant_conversation import AssistantConversation
from app.models.enums import TicketPriority


class PendingWriteKind(StrEnum):
    CREATE_TICKET = "create_ticket"
    UPDATE_STATUS = "update_status"
    UPDATE_DESCRIPTION = "update_description"
    ASSIGN_TICKET = "assign_ticket"


def build_create_ticket_pending(
    *,
    title: str,
    description: str,
    priority: str = TicketPriority.MEDIUM.value,
    assignee_id: str,
    assignee_name: str,
) -> dict[str, Any]:
    return {
        "actionId": str(uuid.uuid4()),
        "kind": PendingWriteKind.CREATE_TICKET.value,
        "title": title,
        "description": description,
        "priority": priority,
        "assigneeId": assignee_id,
        "assigneeName": assignee_name,
    }


def build_update_status_pending(
    *,
    ticket_id: str,
    ticket_display_id: str,
    ticket_title: str,
    current_status: str,
    new_status: str,
) -> dict[str, Any]:
    return {
        "actionId": str(uuid.uuid4()),
        "kind": PendingWriteKind.UPDATE_STATUS.value,
        "ticketId": ticket_id,
        "ticketDisplayId": ticket_display_id,
        "ticketTitle": ticket_title,
        "currentStatus": current_status,
        "newStatus": new_status,
    }


def build_update_description_pending(
    *,
    ticket_id: str,
    ticket_display_id: str,
    ticket_title: str,
    new_description: str,
) -> dict[str, Any]:
    return {
        "actionId": str(uuid.uuid4()),
        "kind": PendingWriteKind.UPDATE_DESCRIPTION.value,
        "ticketId": ticket_id,
        "ticketDisplayId": ticket_display_id,
        "ticketTitle": ticket_title,
        "newDescription": new_description,
    }


def build_assign_ticket_pending(
    *,
    ticket_id: str,
    ticket_display_id: str,
    ticket_title: str,
    assignee_id: str,
    assignee_name: str,
) -> dict[str, Any]:
    return {
        "actionId": str(uuid.uuid4()),
        "kind": PendingWriteKind.ASSIGN_TICKET.value,
        "ticketId": ticket_id,
        "ticketDisplayId": ticket_display_id,
        "ticketTitle": ticket_title,
        "assigneeId": assignee_id,
        "assigneeName": assignee_name,
    }


def save_pending_action(db: Session, conversation: AssistantConversation, payload: dict[str, Any]) -> None:
    conversation.pending_action = payload
    db.add(conversation)
    db.commit()
    db.refresh(conversation)


def clear_pending_action(db: Session, conversation: AssistantConversation) -> None:
    conversation.pending_action = None
    db.add(conversation)
    db.commit()
    db.refresh(conversation)


def get_pending_action(conversation: AssistantConversation) -> dict[str, Any] | None:
    raw = conversation.pending_action
    if not isinstance(raw, dict):
        return None
    return raw
