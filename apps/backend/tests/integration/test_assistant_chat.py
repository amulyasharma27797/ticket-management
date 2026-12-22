from unittest.mock import MagicMock

from fastapi.testclient import TestClient

from app.ai import chat_service as chat_service_module
from app.core.config import settings


def test_assistant_chat_unauthenticated(client: TestClient) -> None:
    response = client.post("/api/v1/assistant/chat", json={"message": "Hello"})
    assert response.status_code == 401
    body = response.json()
    assert body["success"] is False
    assert body["error"]["code"] == "UNAUTHORIZED"


def test_assistant_chat_validation(client: TestClient, auth_headers) -> None:
    response = client.post(
        "/api/v1/assistant/chat",
        json={"message": ""},
        headers=auth_headers(),
    )
    assert response.status_code == 422


def test_assistant_chat_llm_not_configured(
    client: TestClient,
    auth_headers,
    monkeypatch,
) -> None:
    monkeypatch.setattr(settings, "llm_api_key", "")
    response = client.post(
        "/api/v1/assistant/chat",
        json={"message": "What is SLA?"},
        headers=auth_headers(),
    )
    assert response.status_code == 503
    body = response.json()
    assert body["error"]["code"] == "SERVICE_UNAVAILABLE"


def test_assistant_chat_success(
    client: TestClient,
    auth_headers,
    monkeypatch,
) -> None:
    monkeypatch.setattr(settings, "llm_api_key", "test-key")
    fake_client = MagicMock()
    fake_client.complete.return_value = "I can help with general support questions."
    monkeypatch.setattr(chat_service_module, "build_llm_client", lambda: fake_client)

    response = client.post(
        "/api/v1/assistant/chat",
        json={"message": "Hello"},
        headers=auth_headers(),
    )
    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert body["data"]["reply"] == "I can help with general support questions."
    assert body["data"]["model"] == settings.llm_model
    assert body["data"]["citations"] == []
    assert body["data"]["conversationId"]
    fake_client.complete.assert_called_once()
    messages = fake_client.complete.call_args[0][0]
    assert messages[0]["role"] == "system"
    assert messages[1]["role"] == "user"
    assert messages[1]["content"] == "Hello"
