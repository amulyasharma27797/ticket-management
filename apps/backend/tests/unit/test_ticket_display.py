from uuid import UUID

from app.schemas.ticket import TicketResponse
from app.models.enums import TicketPriority, TicketStatus
from datetime import datetime, timezone
from app.utils.ticket_display import ticket_display_id


def test_ticket_response_includes_display_id() -> None:
    uid = UUID("00000000-0000-4000-8000-000000000099")
    now = datetime.now(timezone.utc)
    response = TicketResponse.model_validate(
        {
            "id": uid,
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
    assert dumped["displayId"] == ticket_display_id(uid)