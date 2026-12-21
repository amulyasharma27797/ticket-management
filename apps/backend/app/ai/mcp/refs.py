import re
from uuid import UUID

from app.models.ticket import Ticket
from app.utils.ticket_display import ticket_display_id

_TCK_NUMERIC = re.compile(r"\bTCK-(\d{4,5})\b", re.IGNORECASE)
_UUID = re.compile(
    r"\b[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}\b",
    re.IGNORECASE,
)
_TICKET_INTENT = re.compile(
    r"\b(?:ticket|tck-)\b",
    re.IGNORECASE,
)


def ticket_display_id_for(ticket: Ticket) -> str:
    return ticket_display_id(ticket.id)


def extract_ticket_lookup_tokens(message: str) -> list[str]:
    """Unique ticket refs from a user message, in order of appearance."""
    seen: set[str] = set()
    tokens: list[str] = []

    def add(raw: str) -> None:
        key = raw.strip()
        if not key:
            return
        normalized = key.upper() if key.upper().startswith("TCK-") else key
        if normalized in seen:
            return
        seen.add(normalized)
        tokens.append(key if key.upper().startswith("TCK-") else normalized)

    for match in _TCK_NUMERIC.finditer(message):
        add(match.group(0))
    for match in _UUID.finditer(message):
        add(match.group(0))

    return tokens


def message_requests_ticket_lookup(message: str) -> bool:
    if extract_ticket_lookup_tokens(message):
        return True
    return bool(_TICKET_INTENT.search(message))


def parse_uuid(value: str) -> UUID | None:
    try:
        return UUID(value.strip())
    except (TypeError, ValueError):
        return None