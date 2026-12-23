import uuid
from unittest.mock import MagicMock
from uuid import UUID

from fastapi.testclient import TestClient

from app.ai import chat_service as chat_service_module
from app.ai.agent import nodes as agent_nodes
from app.ai.rag.retrieve import RetrievedChunk
from app.core.config import settings
from app.database.session import SessionLocal
from app.models.enums import UserRole
from app.models.user import User

DEFAULT_PASSWORD = "Password1"


def _admin_headers(client: TestClient) -> dict[str, str]:
    email = f"admin-{uuid.uuid4().hex[:8]}@example.com"
    response = client.post(
        "/api/v1/auth/register",
        json={"name": "Admin User", "email": email, "password": DEFAULT_PASSWORD},
    )
    assert response.status_code == 201, response.text
    data = response.json()["data"]
    db = SessionLocal()
    try:
        user = db.get(User, UUID(data["user"]["id"]))
        assert user is not None
        user.role = UserRole.ADMIN
        db.commit()
    finally:
        db.close()
    return {"Authorization": f"Bearer {data['accessToken']}"}


def test_internal_rag_requires_admin(
    client: TestClient,
    auth_headers,
    monkeypatch,
) -> None:
    monkeypatch.setattr(settings, "llm_api_key", "test-key")
    fake = MagicMock()
    fake.complete.return_value = "Phase docs answer."
    monkeypatch.setattr(chat_service_module, "build_llm_client", lambda: fake)

    response = client.post(
        "/api/v1/assistant/chat",
        headers=auth_headers(),
        json={"message": "What is AI Phase 5?", "ragScope": "internal"},
    )
    assert response.status_code == 403


def test_internal_rag_admin_gets_citations(
    client: TestClient,
    auth_headers,
    monkeypatch,
) -> None:
    monkeypatch.setattr(settings, "llm_api_key", "test-key")
    chunk = RetrievedChunk(
        source="ai-phase-5.md — LangGraph agent",
        text="Phase 5 adds a LangGraph agent with confirm-before-write ticket actions.",
        distance=0.04,
    )
    monkeypatch.setattr(
        agent_nodes,
        "rag_corpus_ready",
        lambda corpus: corpus == "internal",
    )
    monkeypatch.setattr(
        agent_nodes,
        "retrieve_context",
        lambda _query, corpus="support": [chunk] if corpus == "internal" else [],
    )
    fake = MagicMock()
    fake.complete.return_value = "Phase 5 is the LangGraph agent with confirmed writes."
    monkeypatch.setattr(chat_service_module, "build_llm_client", lambda: fake)

    headers = _admin_headers(client)
    response = client.post(
        "/api/v1/assistant/chat",
        headers=headers,
        json={"message": "What does AI Phase 5 deliver?", "ragScope": "internal"},
    )
    assert response.status_code == 200, response.text
    data = response.json()["data"]
    assert any(c.get("origin") == "rag" for c in data["citations"])
    system = fake.complete.call_args[0][0][0]["content"]
    assert "implementation docs" in system.lower()