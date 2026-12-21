from app.ai.rag.store import collection_chunk_count
from app.core.config import settings


def rag_status() -> dict:
    chunk_count = collection_chunk_count() if settings.chroma_configured else 0
    return {
        "configured": settings.chroma_configured,
        "collection": settings.rag_collection_name,
        "chunk_count": chunk_count,
        "top_k": settings.rag_top_k,
        "ready": settings.chroma_configured and chunk_count > 0,
    }
