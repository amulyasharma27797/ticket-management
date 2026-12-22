import json
from unittest.mock import MagicMock

from fastapi.testclient import TestClient

from app.ai import chat_service as chat_service_module
from app.core.config import settings

CREATE_MESSAGE = "Create a ticket: VPN drops overnight for remote staff."

DRAFT_JSON = json.dumps(
    {
        "title": "VPN drops overnight",
        "description": "Remote staff lose VPN connection overnight and cannot reconnect until morning.",
        "priority": "high",
    }
)


def test_create_ticket_propose_confirm_flow(
    client: TestClient,
    auth_headers,
    monkeypatch,
) -> None:
    monkeypatch.setattr(settings, "llm_api_key", "test-key")
    fake_client = MagicMock()
    fake_client.complete.return_value = DRAFT_JSON
    monkeypatch.setattr(chat_service_module, "build_llm_client", lambda: fake_client)

    headers = auth_headers()

    propose = client.post(
        "/api/v1/assistant/chat",
        headers=headers,
        json={"message": CREATE_MESSAGE},
    )
    assert propose.status_code == 200, propose.text
    propose_body = propose.json()["data"]
    assert propose_body.get("pendingAction") is not None
    action_id = propose_body["pendingAction"]["actionId"]
    assert propose_body["pendingAction"]["title"] == "VPN drops overnight"
    conversation_id = propose_body["conversationId"]

    tickets_before = client.get("/api/v1/tickets", headers=headers)
    assert tickets_before.status_code == 200
    count_before = len(tickets_before.json()["data"])

    confirm = client.post(
        "/api/v1/assistant/chat",
        headers=headers,
        json={"message": "", "conversationId": conversation_id, "confirmActionId": action_id},
    )
    assert confirm.status_code == 200, confirm.text
    confirm_body = confirm.json()["data"]
    assert confirm_body.get("pendingAction") is None
    assert "TCK-" in confirm_body["reply"]

    tickets_after = client.get("/api/v1/tickets", headers=headers)
    assert len(tickets_after.json()["data"]) == count_before + 1
    fake_client.complete.assert_called_once()


def test_cancel_pending_ticket_draft(
    client: TestClient,
    auth_headers,
    monkeypatch,
) -> None:
    monkeypatch.setattr(settings, "llm_api_key", "test-key")
    fake_client = MagicMock()
    fake_client.complete.return_value = DRAFT_JSON
    monkeypatch.setattr(chat_service_module, "build_llm_client", lambda: fake_client)

    headers = auth_headers()
    propose = client.post(
        "/api/v1/assistant/chat",
        headers=headers,
        json={"message": CREATE_MESSAGE},
    )
    conversation_id = propose.json()["data"]["conversationId"]

    cancel = client.post(
        "/api/v1/assistant/chat",
        headers=headers,
        json={"message": "", "conversationId": conversation_id, "cancelPendingAction": True},
    )
    assert cancel.status_code == 200
    assert cancel.json()["data"].get("pendingAction") is None
    assert "Cancelled" in cancel.json()["data"]["reply"]


def test_update_description_propose_confirm(
    client: TestClient,
    auth_headers,
    monkeypatch,
) -> None:
    monkeypatch.setattr(settings, "llm_api_key", "test-key")
    headers = auth_headers()

    created = client.post(
        "/api/v1/tickets",
        headers=headers,
        json={
            "title": "Printer jam",
            "description": "Lobby printer jams on every other page.",
            "priority": "medium",
        },
    )
    assert created.status_code == 201
    ticket = created.json()["data"]
    display = ticket["displayId"]

    new_desc = "Lobby printer jams on every other page; error code E3 shows on the panel."
    extract_json = json.dumps({"ticketRef": display, "description": new_desc})

    fake_client = MagicMock()
    fake_client.complete.return_value = extract_json
    monkeypatch.setattr(chat_service_module, "build_llm_client", lambda: fake_client)

    propose = client.post(
        "/api/v1/assistant/chat",
        headers=headers,
        json={
            "message": f"Update description for {display}: {new_desc}",
        },
    )
    assert propose.status_code == 200, propose.text
    pending = propose.json()["data"]["pendingAction"]
    assert pending is not None
    assert pending["kind"] == "update_description"

    confirm = client.post(
        "/api/v1/assistant/chat",
        headers=headers,
        json={
            "message": "",
            "conversationId": propose.json()["data"]["conversationId"],
            "confirmActionId": pending["actionId"],
        },
    )
    assert confirm.status_code == 200
    detail = client.get(f"/api/v1/tickets/{ticket['id']}", headers=headers)
    assert detail.json()["data"]["description"] == new_desc


def test_update_status_already_in_target_state(
    client: TestClient,
    auth_headers,
    monkeypatch,
) -> None:
    monkeypatch.setattr(settings, "llm_api_key", "test-key")
    headers = auth_headers()

    created = client.post(
        "/api/v1/tickets",
        headers=headers,
        json={
            "title": "Already in progress",
            "description": "Ticket used to test duplicate status messaging.",
            "priority": "low",
        },
    )
    ticket = created.json()["data"]
    display = ticket["displayId"]
    client.patch(
        f"/api/v1/tickets/{ticket['id']}/status",
        headers=headers,
        json={"status": "in_progress"},
    )

    extract_json = json.dumps({"ticketRef": display, "status": "in_progress"})
    fake_client = MagicMock()
    fake_client.complete.return_value = extract_json
    monkeypatch.setattr(chat_service_module, "build_llm_client", lambda: fake_client)

    response = client.post(
        "/api/v1/assistant/chat",
        headers=headers,
        json={"message": f"Move {display} to in progress"},
    )
    assert response.status_code == 200, response.text
    body = response.json()["data"]
    assert body.get("pendingAction") is None
    assert "already" in body["reply"].lower()
    assert "in_progress" in body["reply"]


def test_status_change_uses_ticket_from_prior_turn(
    client: TestClient,
    auth_headers,
    monkeypatch,
) -> None:
    monkeypatch.setattr(settings, "llm_api_key", "test-key")
    headers = auth_headers()

    created = client.post(
        "/api/v1/tickets",
        headers=headers,
        json={
            "title": "Follow-up ref",
            "description": "Used to test conversation ticket context.",
            "priority": "medium",
        },
    )
    ticket = created.json()["data"]
    display = ticket["displayId"]

    lookup_client = MagicMock()
    lookup_client.complete.return_value = "It is in progress."
    monkeypatch.setattr(chat_service_module, "build_llm_client", lambda: lookup_client)

    first = client.post(
        "/api/v1/assistant/chat",
        headers=headers,
        json={"message": f"What is the status of {display}?"},
    )
    assert first.status_code == 200, first.text
    conversation_id = first.json()["data"]["conversationId"]

    status_client = MagicMock()
    status_client.complete.return_value = json.dumps({"ticketRef": None, "status": "in_progress"})
    monkeypatch.setattr(chat_service_module, "build_llm_client", lambda: status_client)

    second = client.post(
        "/api/v1/assistant/chat",
        headers=headers,
        json={"message": "Move it to in progress", "conversationId": conversation_id},
    )
    assert second.status_code == 200, second.text
    reply = second.json()["data"]["reply"].lower()
    assert "none" not in reply
    assert "couldn't find" not in reply
    pending = second.json()["data"].get("pendingAction")
    assert pending is not None
    assert pending["kind"] == "update_status"
    assert pending["ticketDisplayId"] == display
    assert pending["newStatus"] == "in_progress"


def test_update_status_rejects_backward_transition(
    client: TestClient,
    auth_headers,
    monkeypatch,
) -> None:
    monkeypatch.setattr(settings, "llm_api_key", "test-key")
    headers = auth_headers()

    created = client.post(
        "/api/v1/tickets",
        headers=headers,
        json={
            "title": "No backward moves",
            "description": "Ticket to verify workflow-only status changes.",
            "priority": "low",
        },
    )
    ticket = created.json()["data"]
    display = ticket["displayId"]
    client.patch(
        f"/api/v1/tickets/{ticket['id']}/status",
        headers=headers,
        json={"status": "in_progress"},
    )

    fake_client = MagicMock()
    fake_client.complete.return_value = json.dumps({"ticketRef": display, "status": "open"})
    monkeypatch.setattr(chat_service_module, "build_llm_client", lambda: fake_client)

    response = client.post(
        "/api/v1/assistant/chat",
        headers=headers,
        json={"message": f"Move {display} back to open"},
    )
    assert response.status_code == 200, response.text
    body = response.json()["data"]
    assert body.get("pendingAction") is None
    assert "can't go" in body["reply"].lower() or "can't" in body["reply"].lower()
    assert "resolved" in body["reply"].lower()