from app.ai.internal_docs import internal_docs_status
from app.ai.rag.corpus import INTERNAL_CORPUS, SUPPORT_CORPUS, RagCorpus, normalize_corpus
from app.ai.rag.store import collection_chunk_count
from app.core.config import settings


def _corpus_status(corpus: RagCorpus, collection_name: str) -> dict:
    chunk_count = collection_chunk_count(corpus) if settings.chroma_configured else 0
    return {
        "collection": collection_name,
        "chunk_count": chunk_count,
        "ready": settings.chroma_configured and chunk_count > 0,
    }


def rag_status() -> dict:
    support = _corpus_status(SUPPORT_CORPUS, settings.rag_collection_name)
    internal = _corpus_status(INTERNAL_CORPUS, settings.rag_internal_collection_name)
    docs = internal_docs_status()
    return {
        "configured": settings.chroma_configured,
        "collection": settings.rag_collection_name,
        "chunk_count": support["chunk_count"],
        "top_k": settings.rag_top_k,
        "ready": support["ready"],
        "internal": {
            **internal,
            "documents_path": docs["path"],
            "source_document_count": docs["document_count"],
            "source_ready": docs["ready"],
        },
    }


def rag_corpus_ready(corpus: RagCorpus | str) -> bool:
    normalized = normalize_corpus(str(corpus))
    if not settings.chroma_configured:
        return False
    if normalized == INTERNAL_CORPUS:
        return collection_chunk_count(INTERNAL_CORPUS) > 0
    return collection_chunk_count(SUPPORT_CORPUS) > 0
