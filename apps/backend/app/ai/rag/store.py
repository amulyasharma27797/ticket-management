from typing import Any

import chromadb
from chromadb.api.models.Collection import Collection

from app.core.config import settings


class VectorStoreError(Exception):
    pass


def get_chroma_client() -> chromadb.HttpClient:
    if not settings.chroma_configured:
        raise VectorStoreError("Chroma is not configured. Set CHROMA_HOST.")
    try:
        return chromadb.HttpClient(
            host=settings.chroma_host.strip(),
            port=settings.chroma_port,
        )
    except Exception as exc:
        raise VectorStoreError("Could not connect to Chroma") from exc


def get_collection() -> Collection:
    client = get_chroma_client()
    return client.get_or_create_collection(
        name=settings.rag_collection_name,
        metadata={"synthetic": "true", "hnsw:space": "cosine"},
    )


def collection_chunk_count() -> int:
    if not settings.chroma_configured:
        return 0
    try:
        collection = get_collection()
        return int(collection.count())
    except (VectorStoreError, Exception):
        return 0


def upsert_chunks(
    *,
    ids: list[str],
    documents: list[str],
    embeddings: list[list[float]],
    metadatas: list[dict[str, Any]],
) -> int:
    collection = get_collection()
    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas,
    )
    return len(ids)


def query_chunks(*, query_embedding: list[float], top_k: int) -> dict[str, Any]:
    collection = get_collection()
    return collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        include=["documents", "metadatas", "distances"],
    )
