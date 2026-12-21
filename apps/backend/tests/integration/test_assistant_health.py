def test_assistant_health_returns_scaffold_status(client) -> None:
    response = client.get("/api/v1/assistant/health")
    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    data = body["data"]
    assert data["status"] == "ok"
    assert data["phase"] == "rag"
    assert data["knowledge_base"]["ready"] is True
    assert data["knowledge_base"]["document_count"] >= 10
    assert data["llm"]["configured"] is False
    assert data["rag"]["configured"] is False
    assert data["rag"]["ready"] is False
