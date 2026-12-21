from unittest.mock import MagicMock

from fastapi.testclient import TestClient

from app.ai import chat_service as chat_service_module
from app.ai.mcp.refs import ticket_display_id
from app.core.config import settings
from app.models.enums import TicketPriority


def test_assistant_chat_ticket_lookup_success(
    client: TestClient,
    auth_headers,
    monkeypatch,
) -> None:
    monkeypatch.setattr(settings, "llm_api_key", "test-key")
    fake_client = MagicMock()
    fake_client.complete.return_value = "That ticket is currently open."
    monkeypatch.setattr(chat_service_module, "build_llm_client", lambda: fake_client)

    headers = auth_headers()
    create = client.post(
        "/api/v1/tickets",
        headers=headers,
        json={
            "title": "VPN drops overnight",
            "description": "Connection resets around 2am for remote staff.",
            "priority": TicketPriority.HIGH.value,
        },
    )
    assert create.status_code == 201, create.text
    ticket_id = create.json()["data"]["id"]
    display = ticket_display_id(__import__("uuid").UUID(ticket_id))

    response = client.post(
        "/api/v1/assistant/chat",
        headers=headers,
        json={"message": f"What is the status of ticket {display}?"},
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["success"] is True
    assert body["data"]["tool_status"]
    assert display in body["data"]["tool_status"][0]
    assert any(c.get("origin") == "mcp" for c in body["data"]["citations"])

    messages = fake_client.complete.call_args[0][0]
    system = messages[0]["content"]
    assert "Live ticket tool results" in system


def test_assistant_chat_ticket_forbidden_other_users_ticket(
    client: TestClient,
    auth_headers,
    monkeypatch,
) -> None:
    monkeypatch.setattr(settings, "llm_api_key", "test-key")
    fake_client = MagicMock()
    fake_client.complete.return_value = "You cannot view that ticket."
    monkeypatch.setattr(chat_service_module, "build_llm_client", lambda: fake_client)

    owner_headers = auth_headers()
    other_headers = auth_headers()

    create = client.post(
        "/api/v1/tickets",
        headers=owner_headers,
        json={
            "title": "Private issue",
            "description": "Only the requester should see this ticket.",
            "priority": TicketPriority.MEDIUM.value,
        },
    )
    assert create.status_code == 201
    ticket_id = create.json()["data"]["id"]

    response = client.post(
        "/api/v1/assistant/chat",
        headers=other_headers,
        json={"message": f"Status of ticket {ticket_id}?"},
    )
    assert response.status_code == 200
    tool_status = response.json()["data"]["tool_status"]
    assert tool_status
    assert "not allowed" in tool_status[0].lower() or "not found" in tool_status[0].lower()