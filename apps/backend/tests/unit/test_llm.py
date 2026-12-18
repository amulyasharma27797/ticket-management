from unittest.mock import MagicMock, patch

import pytest

from app.ai.llm import (
    GeminiLLMClient,
    LLMRequestError,
    build_llm_client,
    messages_to_gemini_body,
)


def test_messages_to_gemini_body_maps_roles() -> None:
    body = messages_to_gemini_body(
        [
            {"role": "system", "content": "You are Chaser."},
            {"role": "user", "content": "Hello"},
        ]
    )
    assert body["systemInstruction"]["parts"][0]["text"] == "You are Chaser."
    assert body["contents"] == [{"role": "user", "parts": [{"text": "Hello"}]}]


def test_gemini_complete_parses_response() -> None:
    client = GeminiLLMClient(api_key="test-key", model="gemini-2.0-flash")
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "candidates": [{"content": {"parts": [{"text": "Hi there"}]}}]
    }

    with patch("app.ai.llm.httpx.post", return_value=mock_response) as post:
        reply = client.complete([{"role": "user", "content": "Hi"}])

    assert reply == "Hi there"
    call_kwargs = post.call_args.kwargs
    assert "gemini-2.0-flash:generateContent" in post.call_args.args[0]
    assert call_kwargs["headers"]["x-goog-api-key"] == "test-key"


def test_build_llm_client_gemini(monkeypatch) -> None:
    monkeypatch.setattr("app.ai.llm.settings.llm_provider", "gemini")
    monkeypatch.setattr("app.ai.llm.settings.llm_api_key", "key")
    monkeypatch.setattr("app.ai.llm.settings.llm_model", "gemini-2.0-flash")
    client = build_llm_client()
    assert isinstance(client, GeminiLLMClient)


def test_build_llm_client_unknown_provider(monkeypatch) -> None:
    monkeypatch.setattr("app.ai.llm.settings.llm_provider", "unknown")
    with pytest.raises(LLMRequestError, match="Unsupported"):
        build_llm_client()
