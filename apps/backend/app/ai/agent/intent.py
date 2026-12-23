import json
import re
from typing import Literal

from app.ai.mcp.refs import (
    clean_ticket_ref_value,
    extract_ticket_lookup_tokens,
    message_requests_ticket_lookup,
)
from app.models.enums import TicketPriority, TicketStatus

WriteKind = Literal["create_ticket", "update_status", "update_description", "assign_ticket"]

_CREATE_INTENT = re.compile(
    r"\b(create|open|file|submit|raise)\b.{0,40}\b(ticket|case|issue)\b",
    re.IGNORECASE,
)
_ASSIGN_INTENT = re.compile(r"\b(assign|reassign|give)\b.{0,20}\b(ticket|this|it|to)\b", re.IGNORECASE)
_ASSIGN_INTENT_ALT = re.compile(r"\bassign\b.{0,30}\bTCK-", re.IGNORECASE)
_STATUS_INTENT = re.compile(
    r"\b(change|update|set|move|mark)\b.{0,40}\b(status|state)\b",
    re.IGNORECASE,
)
_STATUS_TO_INTENT = re.compile(
    r"\b(set|move|mark)\b.{0,30}\b(open|in[ -]?progress|resolved|closed|cancelled)\b",
    re.IGNORECASE,
)
_CLOSE_CANCEL_TICKET = re.compile(
    r"\b(close|cancel)\b.{0,30}\b((my|the)\s+)?(ticket|case)\b",
    re.IGNORECASE,
)
_CLOSE_CANCEL_REF = re.compile(r"\b(close|cancel)\b.{0,25}\bTCK-", re.IGNORECASE)
_DESCRIPTION_INTENT = re.compile(
    r"\b(change|update|edit|rewrite)\b.{0,40}\bdescription\b",
    re.IGNORECASE,
)


def detect_write_kind(message: str) -> WriteKind | None:
    if _CREATE_INTENT.search(message):
        return "create_ticket"
    if _ASSIGN_INTENT.search(message) or _ASSIGN_INTENT_ALT.search(message):
        return "assign_ticket"
    if (
        _STATUS_INTENT.search(message)
        or _STATUS_TO_INTENT.search(message)
        or _CLOSE_CANCEL_TICKET.search(message)
        or _CLOSE_CANCEL_REF.search(message)
    ):
        return "update_status"
    if _DESCRIPTION_INTENT.search(message):
        return "update_description"
    return None


def detect_write_intent(message: str) -> bool:
    return detect_write_kind(message) is not None


def classify_message(message: str) -> tuple[str, bool, bool, bool, WriteKind | None]:
    """Returns route label, enable_rag, enable_mcp, write_intent, write_kind."""
    write_kind = detect_write_kind(message)
    if write_kind:
        return (
            "write_probe",
            write_kind == "create_ticket",
            write_kind != "create_ticket",
            True,
            write_kind,
        )

    policy_rag = re.search(
        r"\b(sla|policy|how do|what is|p1|p2|response target|resolution)\b",
        message,
        re.I,
    )
    if policy_rag and not extract_ticket_lookup_tokens(message):
        return "policy", True, False, False, None

    ticket_lookup = message_requests_ticket_lookup(message)
    if ticket_lookup:
        return "ticket_lookup", False, True, False, None
    if len(message.split()) <= 2:
        return "chat", False, False, False, None
    return "general", True, ticket_lookup, False, None


def detect_route(message: str) -> tuple[str, bool, bool, bool]:
    route, enable_rag, enable_mcp, write_intent, _kind = classify_message(message)
    return route, enable_rag, enable_mcp, write_intent


def _strip_json_fence(raw: str) -> str:
    text = raw.strip()
    if text.startswith("```"):
        text = re.sub(r"^```\w*\n?", "", text)
        text = re.sub(r"\n?```$", "", text)
    return text.strip()


def _loads_json(raw: str) -> dict | None:
    try:
        data = json.loads(_strip_json_fence(raw))
    except json.JSONDecodeError:
        return None
    return data if isinstance(data, dict) else None


def parse_create_ticket_json(raw: str) -> dict[str, str] | None:
    data = _loads_json(raw)
    if not data:
        return None
    title = str(data.get("title", "")).strip()
    description = str(data.get("description", "")).strip()
    priority = str(data.get("priority", "medium")).strip().lower()
    if len(title) < 3 or len(description) < 10:
        return None
    if priority not in {p.value for p in TicketPriority}:
        priority = TicketPriority.MEDIUM.value
    return {"title": title, "description": description, "priority": priority}


def _normalize_status(raw: str) -> str | None:
    cleaned = raw.strip().lower().replace("-", " ").replace("_", " ")
    cleaned = re.sub(r"\s+", " ", cleaned)
    aliases = {
        "open": TicketStatus.OPEN.value,
        "in progress": TicketStatus.IN_PROGRESS.value,
        "inprogress": TicketStatus.IN_PROGRESS.value,
        "resolved": TicketStatus.RESOLVED.value,
        "closed": TicketStatus.CLOSED.value,
        "cancelled": TicketStatus.CANCELLED.value,
        "canceled": TicketStatus.CANCELLED.value,
    }
    if cleaned in {s.value for s in TicketStatus}:
        return cleaned.replace(" ", "_") if " " in cleaned else cleaned
    return aliases.get(cleaned)


def parse_update_status_json(raw: str) -> dict[str, str] | None:
    data = _loads_json(raw)
    if not data:
        return None
    ticket_ref = clean_ticket_ref_value(data.get("ticketRef"))
    status = _normalize_status(str(data.get("status", "")))
    if status is None:
        return None
    return {"ticket_ref": ticket_ref, "status": status}


def parse_update_description_json(raw: str) -> dict[str, str] | None:
    data = _loads_json(raw)
    if not data:
        return None
    ticket_ref = clean_ticket_ref_value(data.get("ticketRef"))
    description = str(data.get("description", "")).strip()
    if len(description) < 10:
        return None
    return {"ticket_ref": ticket_ref, "description": description}


def parse_assign_ticket_json(raw: str) -> dict[str, str] | None:
    data = _loads_json(raw)
    if not data:
        return None
    ticket_ref = clean_ticket_ref_value(data.get("ticketRef"))
    assignee_name = str(data.get("assigneeName", "")).strip()
    if len(assignee_name) < 2:
        return None
    return {"ticket_ref": ticket_ref, "assignee_name": assignee_name}


def ticket_ref_from_message(message: str) -> str | None:
    tokens = extract_ticket_lookup_tokens(message)
    return tokens[0] if tokens else None