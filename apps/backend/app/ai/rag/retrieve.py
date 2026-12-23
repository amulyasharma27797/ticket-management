from dataclasses import dataclass

from app.ai.embeddings import EmbeddingError, embed_texts
from app.ai.rag.corpus import SUPPORT_CORPUS, RagCorpus
from app.ai.rag.relevance import max_distance_for_query
from app.ai.rag.store import VectorStoreError, query_chunks
from app.core.config import settings


@dataclass(frozen=True)
class RetrievedChunk:
    source: str
    text: str
    distance: float | None


def retrieve_context(
    query: str,
    *,
    top_k: int | None = None,
    corpus: RagCorpus = SUPPORT_CORPUS,
) -> list[RetrievedChunk]:
    limit = top_k or settings.rag_top_k
    try:
        vectors = embed_texts([query])
    except EmbeddingError:
        return []

    try:
        result = query_chunks(query_embedding=vectors[0], top_k=limit, corpus=corpus)
    except VectorStoreError:
        return []

    documents = (result.get("documents") or [[]])[0]
    metadatas = (result.get("metadatas") or [[]])[0]
    distances = (result.get("distances") or [[]])[0]

    max_distance = max_distance_for_query(query, base_max=settings.rag_max_distance)
    if max_distance <= 0:
        return []
    chunks: list[RetrievedChunk] = []
    for doc, meta, distance in zip(documents, metadatas, distances, strict=False):
        if not doc:
            continue
        dist = float(distance) if distance is not None else None
        if dist is None or dist > max_distance:
            continue
        source = str((meta or {}).get("source", "unknown"))
        chunks.append(
            RetrievedChunk(
                source=source,
                text=str(doc),
                distance=dist,
            )
        )
    return chunks


def format_context_block(chunks: list[RetrievedChunk]) -> str:
    if not chunks:
        return ""
    blocks: list[str] = []
    for index, chunk in enumerate(chunks, start=1):
        blocks.append(f"[{index}] Source: {chunk.source}\n{chunk.text}")
    return "\n\n---\n\n".join(blocks)
