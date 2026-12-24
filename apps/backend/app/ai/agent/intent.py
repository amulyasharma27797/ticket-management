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
_ADD_DESCRIPTION_INTENT = re.compile(
    r"\b(add|append|put|include)\b.{0,50}\b(description|details)\b",
    re.IGNORECASE,
)
_MISTAKE_INTENT = re.compile(
    r"\b(mistake|wrong|by mistake|accidentally|duplicate)\b",
    re.IGNORECASE,
)
_CANCEL_MISTAKE_INTENT = re.compile(
    r"\b(cancel|delete|remove|discard)\b.{0,40}\b(ticket|one|it)\b",
    re.IGNORECASE,
)
_LIST_VERB = re.compile(
    r"\b(list|show|what are|give me|see|fetch|display)\b",
    re.IGNORECASE,
)
_LIST_TICKETS = re.compile(r"\btickets?\b", re.IGNORECASE)
_LIST_CREATED_ME = re.compile(
    r"\b(tickets?\s+)?(i|we)\s+(created|opened|filed|submitted|raised)\b|"
    r"\bcreated\s+by\s+me\b|"
    r"\bmy\s+created\s+tickets?\b",
    re.IGNORECASE,
)
_LIST_ASSIGNED_ME = re.compile(
    r"\bassigned\s+to\s+me\b|"
    r"\bmy\s+assigned\s+tickets?\b|"
    r"\btickets?\s+assigned\s+to\s+me\b",
    re.IGNORECASE,
)
_LIST_ASSIGNED_TO = re.compile(
    r"\bassigned\s+to\s+(?!me\b)([A-Za-z][A-Za-z.' -]{1,48})",
    re.IGNORECASE,
)
_LIST_CREATED_BY = re.compile(
    r"\bcreated\s+by\s+(?!me\b)([A-Za-z][A-Za-z.' -]{1,48})",
    re.IGNORECASE,
)
_LIST_INVOLVING = re.compile(
    r"\b(involving|for)\s+([A-Za-z][A-Za-z.' -]{1,48})",
    re.IGNORECASE,
)


def detect_ticket_list(message: str) -> tuple[str | None, str | None]:
    """Returns (list_scope, optional user name hint) when the user wants a ticket listing."""
    if _CREATE_INTENT.search(message) and not _LIST_VERB.search(message):
        return None, None
    if not _LIST_TICKETS.search(message) and not _LIST_VERB.search(message):
        return None, None

    if _LIST_CREATED_ME.search(message):
        return "created_by_me", None
    if _LIST_ASSIGNED_ME.search(message):
        return "assigned_to_me", None

    m = _LIST_ASSIGNED_TO.search(message)
    if m:
        return "assigned_to", m.group(1).strip()
    m = _LIST_CREATED_BY.search(message)
    if m:
        return "created_by", m.group(1).strip()
    m = _LIST_INVOLVING.search(message)
    if m:
        return "involving", m.group(2).strip()

    if _LIST_VERB.search(message) and _LIST_TICKETS.search(message):
        if re.search(r"\bmy\b", message, re.I):
            return "involving", None
        return "involving", None

    return None, None


def detect_write_kind(message: str, *, context_ticket_ref: str | None = None) -> WriteKind | None:
    ticket_tokens = extract_ticket_lookup_tokens(message)
    if context_ticket_ref and not ticket_tokens and re.search(
        r"\b(update|change|edit|assign|close|cancel|it|ticket|description)\b",
        message,
        re.IGNORECASE,
    ):
        return "update_description"
    if ticket_tokens:
        if _DESCRIPTION_INTENT.search(message) or _ADD_DESCRIPTION_INTENT.search(message):
            return "update_description"
        if _MISTAKE_INTENT.search(message) and _CANCEL_MISTAKE_INTENT.search(message):
            return "update_status"
        if _MISTAKE_INTENT.search(message) and not _CREATE_INTENT.search(message):
            if _ADD_DESCRIPTION_INTENT.search(message) or _DESCRIPTION_INTENT.search(message):
                return "update_description"
            if len(message.strip()) > 80:
                return "update_description"
    if _CREATE_INTENT.search(message):
        if ticket_tokens and (_MISTAKE_INTENT.search(message) or _ADD_DESCRIPTION_INTENT.search(message)):
            return "update_description"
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


def detect_write_intent(message: str, *, context_ticket_ref: str | None = None) -> bool:
    return detect_write_kind(message, context_ticket_ref=context_ticket_ref) is not None


def classify_message(
    message: str,
    *,
    context_ticket_ref: str | None = None,
) -> tuple[str, bool, bool, bool, WriteKind | None]:
    """Returns route label, enable_rag, enable_mcp, write_intent, write_kind."""
    write_kind = detect_write_kind(message, context_ticket_ref=context_ticket_ref)
    if write_kind:
        return (
            "write_probe",
            write_kind == "create_ticket",
            write_kind != "create_ticket",
            True,
            write_kind,
        )

    list_scope, _list_hint = detect_ticket_list(message)
    if list_scope:
        return "ticket_list", False, True, False, None

    policy_rag = re.search(
        r"\b(sla|policy|how do|what is|p1|p2|response target|resolution)\b",
        message,
        re.I,
    )
    if policy_rag and not extract_ticket_lookup_tokens(message) and not context_ticket_ref:
        return "policy", True, False, False, None

    ticket_lookup = message_requests_ticket_lookup(message) or bool(context_ticket_ref)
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
    assignee_name = str(data.get("assigneeName", "")).strip()
    if len(title) < 3 or len(description) < 10:
        return None
    if priority not in {p.value for p in TicketPriority}:
        priority = TicketPriority.MEDIUM.value
    result: dict[str, str] = {"title": title, "description": description, "priority": priority}
    if assignee_name:
        result["assignee_name"] = assignee_name
    return result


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
