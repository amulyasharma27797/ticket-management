from uuid import UUID

from app.ai.mcp.refs import extract_ticket_lookup_tokens
from app.utils.ticket_display import ticket_display_id


def test_ticket_display_id_stable() -> None:
    uid = UUID("00000000-0000-4000-8000-000000000001")
    assert ticket_display_id(uid) == ticket_display_id(uid)


def test_extract_tokens_uuid_and_tck() -> None:
    message = "Check TCK-1001 and ticket f47ac10b-58cc-4372-a567-0e02b2c3d479 please"
    tokens = extract_ticket_lookup_tokens(message)
    assert tokens[0].upper() == "TCK-1001"
    assert "f47ac10b-58cc-4372-a567-0e02b2c3d479" in tokens[1].lower()