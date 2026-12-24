import re
from uuid import UUID

from app.models.ticket import Ticket
from app.utils.ticket_display import ticket_display_id

_TCK_NUMERIC = re.compile(r"\bTCK-(\d{4,5})\b", re.IGNORECASE)
_BARE_DISPLAY_NUM = re.compile(r"\b#?(1\d{3}|[2-9]\d{3})\b")
_UUID = re.compile(
    r"\b[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}\b",
    re.IGNORECASE,
)
_TICKET_INTENT = re.compile(
    r"\b(?:ticket|tck-)\b",
    re.IGNORECASE,
)

DISPLAY_NUM_MIN = 1000


def clean_ticket_ref_value(value: object | None) -> str:
    if value is None:
        return ""
    text = str(value).strip()
    if text.lower() in {"", "none", "null", "n/a", "it", "this"}:
        return ""
    return text


def ticket_display_id_for(ticket: Ticket) -> str:
    return ticket_display_id(ticket)


def normalize_ticket_display_ref(raw: str) -> str:
    """Accept TCK-####, bare display numbers (e.g. 8463), or pass through UUIDs unchanged."""
    text = raw.strip()
    if not text:
        return text
    if parse_uuid(text) is not None:
        return text
    upper = text.upper()
    if upper.startswith("TCK-"):
        return upper
    digits = text.lstrip("#")
    if digits.isdigit():
        value = int(digits)
        if value >= DISPLAY_NUM_MIN:
            return f"TCK-{value}"
    return text


def extract_ticket_lookup_tokens(message: str) -> list[str]:
    """Unique ticket refs from a user message, in order of appearance."""
    seen: set[str] = set()
    tokens: list[str] = []

    def add(raw: str) -> None:
        if parse_uuid(raw.strip()) is not None:
            key = raw.strip()
            normalized = key.lower()
        else:
            normalized = normalize_ticket_display_ref(raw)
            key = normalized
        if not key or normalized in seen:
            return
        seen.add(normalized)
        tokens.append(key if parse_uuid(key) else normalized)

    uuid_spans = [(match.start(), match.end()) for match in _UUID.finditer(message)]

    def inside_uuid(index: int) -> bool:
        return any(start <= index < end for start, end in uuid_spans)

    for match in _TCK_NUMERIC.finditer(message):
        add(match.group(0))
    for match in _UUID.finditer(message):
        add(match.group(0))
    for match in _BARE_DISPLAY_NUM.finditer(message):
        if inside_uuid(match.start()):
            continue
        add(match.group(1))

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
