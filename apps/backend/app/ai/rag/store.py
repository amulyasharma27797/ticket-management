from typing import Any

import chromadb
from chromadb.api.models.Collection import Collection

from app.ai.rag.corpus import SUPPORT_CORPUS, RagCorpus, collection_name_for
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


def get_collection(corpus: RagCorpus = SUPPORT_CORPUS) -> Collection:
    client = get_chroma_client()
    name = collection_name_for(corpus)
    metadata = {"hnsw:space": "cosine"}
    if corpus == SUPPORT_CORPUS:
        metadata["synthetic"] = "true"
    else:
        metadata["corpus"] = "internal"
    return client.get_or_create_collection(name=name, metadata=metadata)


def collection_chunk_count(corpus: RagCorpus = SUPPORT_CORPUS) -> int:
    if not settings.chroma_configured:
        return 0
    try:
        collection = get_collection(corpus)
        return int(collection.count())
    except (VectorStoreError, Exception):
        return 0


def upsert_chunks(
    *,
    ids: list[str],
    documents: list[str],
    embeddings: list[list[float]],
    metadatas: list[dict[str, Any]],
    corpus: RagCorpus = SUPPORT_CORPUS,
) -> int:
    collection = get_collection(corpus)
    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas,
    )
    return len(ids)


def query_chunks(
    *,
    query_embedding: list[float],
    top_k: int,
    corpus: RagCorpus = SUPPORT_CORPUS,
) -> dict[str, Any]:
    collection = get_collection(corpus)
    return collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        include=["documents", "metadatas", "distances"],
    )
