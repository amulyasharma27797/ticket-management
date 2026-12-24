from uuid import UUID

from app.ai.mcp.refs import (
    clean_ticket_ref_value,
    extract_ticket_lookup_tokens,
    normalize_ticket_display_ref,
)
from app.models.enums import TicketPriority, TicketStatus
from app.models.ticket import Ticket
from app.utils.ticket_display import ticket_display_id


def test_ticket_display_id_from_ticket_model() -> None:
    ticket = Ticket(
        id=UUID("00000000-0000-4000-8000-000000000001"),
        ticket_number=1001,
        title="t",
        description="d" * 12,
        priority=TicketPriority.MEDIUM,
        status=TicketStatus.OPEN,
        created_by_id=UUID("00000000-0000-4000-8000-000000000002"),
    )
    assert ticket_display_id(ticket) == "TCK-1001"


def test_extract_tokens_uuid_and_tck() -> None:
    message = "Check TCK-1001 and ticket f47ac10b-58cc-4372-a567-0e02b2c3d479 please"
    tokens = extract_ticket_lookup_tokens(message)
    assert tokens[0].upper() == "TCK-1001"
    assert "f47ac10b-58cc-4372-a567-0e02b2c3d479" in tokens[1].lower()


def test_normalize_bare_display_number() -> None:
    assert normalize_ticket_display_ref("8463") == "TCK-8463"
    assert normalize_ticket_display_ref("TCK-8463") == "TCK-8463"
    assert normalize_ticket_display_ref("#8463") == "TCK-8463"


def test_clean_ticket_ref_ignores_null_sentinels() -> None:
    assert clean_ticket_ref_value(None) == ""
    assert clean_ticket_ref_value("None") == ""
    assert clean_ticket_ref_value("null") == ""


def test_extract_bare_display_number() -> None:
    tokens = extract_ticket_lookup_tokens("Move 8463 to in progress")
    assert tokens == ["TCK-8463"]
