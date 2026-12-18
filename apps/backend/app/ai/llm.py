from typing import Any, Protocol

import httpx

from app.core.config import settings

SUPPORTED_LLM_PROVIDERS = frozenset({"openai", "gemini"})


class LLMClient(Protocol):
    def complete(self, messages: list[dict[str, str]]) -> str: ...


class LLMRequestError(Exception):
    pass


def messages_to_gemini_body(messages: list[dict[str, str]]) -> dict[str, Any]:
    system_parts: list[str] = []
    contents: list[dict[str, Any]] = []

    for message in messages:
        role = message.get("role", "")
        text = str(message.get("content", "")).strip()
        if not text:
            continue
        if role == "system":
            system_parts.append(text)
            continue
        if role == "assistant":
            gemini_role = "model"
        elif role == "user":
            gemini_role = "user"
        else:
            continue
        contents.append({"role": gemini_role, "parts": [{"text": text}]})

    if not contents:
        raise LLMRequestError("No user or assistant content for Gemini request")

    body: dict[str, Any] = {"contents": contents}
    if system_parts:
        body["systemInstruction"] = {"parts": [{"text": "\n\n".join(system_parts)}]}
    return body


class OpenAILLMClient:
    def __init__(self, *, api_key: str, model: str) -> None:
        self._api_key = api_key
        self._model = model

    def complete(self, messages: list[dict[str, str]]) -> str:
        try:
            response = httpx.post(
                "https://api.openai.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {self._api_key}",
                    "Content-Type": "application/json",
                },
                json={"model": self._model, "messages": messages},
                timeout=60.0,
            )
        except httpx.HTTPError as exc:
            raise LLMRequestError("LLM request failed") from exc

        if response.status_code >= 400:
            raise LLMRequestError(f"LLM provider returned {response.status_code}")

        try:
            return str(response.json()["choices"][0]["message"]["content"]).strip()
        except (KeyError, IndexError, TypeError) as exc:
            raise LLMRequestError("Unexpected LLM response shape") from exc


class GeminiLLMClient:
    def __init__(self, *, api_key: str, model: str) -> None:
        self._api_key = api_key
        self._model = model.strip().removeprefix("models/")

    def complete(self, messages: list[dict[str, str]]) -> str:
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/{self._model}:generateContent"
        )
        try:
            response = httpx.post(
                url,
                headers={
                    "x-goog-api-key": self._api_key,
                    "Content-Type": "application/json",
                },
                json=messages_to_gemini_body(messages),
                timeout=60.0,
            )
        except httpx.HTTPError as exc:
            raise LLMRequestError("LLM request failed") from exc

        if response.status_code >= 400:
            raise LLMRequestError(f"LLM provider returned {response.status_code}")

        try:
            data = response.json()
            parts = data["candidates"][0]["content"]["parts"]
            text = "".join(str(part.get("text", "")) for part in parts).strip()
            if not text:
                raise KeyError("empty text")
            return text
        except (KeyError, IndexError, TypeError) as exc:
            raise LLMRequestError("Unexpected LLM response shape") from exc


def build_llm_client() -> LLMClient:
    provider = settings.llm_provider.strip().lower()
    api_key = settings.llm_api_key.strip()
    model = settings.llm_model.strip()

    if provider == "openai":
        return OpenAILLMClient(api_key=api_key, model=model)
    if provider == "gemini":
        return GeminiLLMClient(api_key=api_key, model=model)

    raise LLMRequestError(
        f"Unsupported LLM provider: {settings.llm_provider}. "
        f"Use one of: {', '.join(sorted(SUPPORTED_LLM_PROVIDERS))}."
    )
