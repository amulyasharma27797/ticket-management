from unittest.mock import MagicMock
from uuid import uuid4

from fastapi.testclient import TestClient

from app.ai import chat_service as chat_service_module
from app.core.config import settings


def test_assistant_chat_multi_turn_includes_history(
    client: TestClient,
    auth_headers,
    monkeypatch,
) -> None:
    monkeypatch.setattr(settings, "llm_api_key", "test-key")
    fake_client = MagicMock()
    fake_client.complete.side_effect = [
        "First reply.",
        "Second reply with context.",
    ]
    monkeypatch.setattr(chat_service_module, "build_llm_client", lambda: fake_client)

    headers = auth_headers()
    first = client.post(
        "/api/v1/assistant/chat",
        headers=headers,
        json={"message": "Remember my name is Ada."},
    )
    assert first.status_code == 200, first.text
    conversation_id = first.json()["data"]["conversationId"]

    second = client.post(
        "/api/v1/assistant/chat",
        headers=headers,
        json={"message": "What name did I give?", "conversationId": conversation_id},
    )
    assert second.status_code == 200
    assert second.json()["data"]["conversationId"] == conversation_id

    second_call_messages = fake_client.complete.call_args_list[1][0][0]
    roles_and_snippets = [(m["role"], m["content"]) for m in second_call_messages]
    assert any("Remember my name is Ada." in content for _role, content in roles_and_snippets)
    assert any("First reply." in content for _role, content in roles_and_snippets)


def test_assistant_conversation_reset_starts_fresh(
    client: TestClient,
    auth_headers,
    monkeypatch,
) -> None:
    monkeypatch.setattr(settings, "llm_api_key", "test-key")
    fake_client = MagicMock()
    fake_client.complete.return_value = "Hello."
    monkeypatch.setattr(chat_service_module, "build_llm_client", lambda: fake_client)

    headers = auth_headers()
    client.post(
        "/api/v1/assistant/chat",
        headers=headers,
        json={"message": "Hi"},
    )
    reset = client.post("/api/v1/assistant/conversation/reset", headers=headers)
    assert reset.status_code == 200
    new_id = reset.json()["data"]["conversationId"]

    follow = client.post(
        "/api/v1/assistant/chat",
        headers=headers,
        json={"message": "Follow up", "conversationId": new_id},
    )
    assert follow.status_code == 200

    history = client.get(
        f"/api/v1/assistant/conversation?conversationId={new_id}",
        headers=headers,
    )
    assert history.status_code == 200
    messages = history.json()["data"]["messages"]
    assert len(messages) == 2


def test_assistant_chat_stale_conversation_id_still_succeeds(
    client: TestClient,
    auth_headers,
    monkeypatch,
) -> None:
    monkeypatch.setattr(settings, "llm_api_key", "test-key")
    fake_client = MagicMock()
    fake_client.complete.return_value = "Hello again."
    monkeypatch.setattr(chat_service_module, "build_llm_client", lambda: fake_client)

    headers = auth_headers()
    bogus = str(uuid4())
    response = client.post(
        "/api/v1/assistant/chat",
        headers=headers,
        json={"message": "Hi", "conversationId": bogus},
    )
    assert response.status_code == 200, response.text
    assert response.json()["data"]["conversationId"] != bogus