import httpx

from app.core.config import settings


class EmbeddingError(Exception):
    pass


def embed_texts(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []

    provider = settings.llm_provider.strip().lower()
    if provider == "gemini":
        return _gemini_embed(texts)
    if provider == "openai":
        return _openai_embed(texts)

    raise EmbeddingError(f"Embeddings not supported for provider: {settings.llm_provider}")


def _gemini_embed(texts: list[str]) -> list[list[float]]:
    model = settings.embedding_model_name
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:batchEmbedContents"
    requests = [
        {
            "model": f"models/{model}",
            "content": {"parts": [{"text": text}]},
        }
        for text in texts
    ]
    try:
        response = httpx.post(
            url,
            headers={
                "x-goog-api-key": settings.llm_api_key.strip(),
                "Content-Type": "application/json",
            },
            json={"requests": requests},
            timeout=120.0,
        )
    except httpx.HTTPError as exc:
        raise EmbeddingError("Embedding request failed") from exc

    if response.status_code >= 400:
        raise EmbeddingError(f"Embedding provider returned {response.status_code}")

    try:
        embeddings = response.json()["embeddings"]
        return [list(item["values"]) for item in embeddings]
    except (KeyError, TypeError, IndexError) as exc:
        raise EmbeddingError("Unexpected embedding response shape") from exc


def _openai_embed(texts: list[str]) -> list[list[float]]:
    model = settings.embedding_model_name
    try:
        response = httpx.post(
            "https://api.openai.com/v1/embeddings",
            headers={
                "Authorization": f"Bearer {settings.llm_api_key.strip()}",
                "Content-Type": "application/json",
            },
            json={"model": model, "input": texts},
            timeout=120.0,
        )
    except httpx.HTTPError as exc:
        raise EmbeddingError("Embedding request failed") from exc

    if response.status_code >= 400:
        raise EmbeddingError(f"Embedding provider returned {response.status_code}")

    try:
        data = sorted(response.json()["data"], key=lambda row: row["index"])
        return [list(row["embedding"]) for row in data]
    except (KeyError, TypeError, IndexError) as exc:
        raise EmbeddingError("Unexpected embedding response shape") from exc
