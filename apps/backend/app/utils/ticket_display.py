import re
from uuid import UUID

from app.models.ticket import Ticket

_TCK_PREFIX = re.compile(r"^TCK-(\d+)$", re.IGNORECASE)


def format_ticket_display_id(ticket_number: int) -> str:
    return f"TCK-{ticket_number}"


def ticket_display_id(ticket_or_number: Ticket | int | UUID) -> str:
    """Human-friendly ticket ref for UI and Chaser (backed by `ticket_number`)."""
    if isinstance(ticket_or_number, Ticket):
        return format_ticket_display_id(ticket_or_number.ticket_number)
    if isinstance(ticket_or_number, int):
        return format_ticket_display_id(ticket_or_number)
    raise TypeError("ticket_display_id expects a Ticket or ticket_number int")


def parse_ticket_number_from_ref(raw: str) -> int | None:
    text = raw.strip().upper()
    if text.startswith("TCK-"):
        match = _TCK_PREFIX.match(text)
        if match:
            return int(match.group(1))
        return None
    digits = text.lstrip("#")
    if digits.isdigit():
        value = int(digits)
        if value >= 1000:
            return value
    return None
