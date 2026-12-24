from datetime import datetime, timezone
from uuid import UUID

from app.models.enums import TicketPriority, TicketStatus
from app.schemas.ticket import TicketResponse
from app.utils.ticket_display import format_ticket_display_id, parse_ticket_number_from_ref


def test_ticket_response_includes_display_id() -> None:
    uid = UUID("00000000-0000-4000-8000-000000000099")
    now = datetime.now(timezone.utc)
    response = TicketResponse.model_validate(
        {
            "id": uid,
            "ticket_number": 1001,
            "title": "Test",
            "description": "Desc long enough here",
            "priority": TicketPriority.LOW,
            "status": TicketStatus.OPEN,
            "assigned_to_id": None,
            "created_by_id": uid,
            "created_at": now,
            "updated_at": now,
            "comment_count": 0,
        }
    )
    dumped = response.model_dump(by_alias=True)
    assert dumped["displayId"] == "TCK-1001"
    assert dumped["ticketNumber"] == 1001


def test_parse_ticket_number_from_ref() -> None:
    assert parse_ticket_number_from_ref("TCK-1001") == 1001
    assert parse_ticket_number_from_ref("8463") == 8463
    assert parse_ticket_number_from_ref("#1002") == 1002
