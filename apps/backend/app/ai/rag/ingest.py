from app.ai.embeddings import EmbeddingError, embed_texts
from app.ai.internal_docs import resolve_internal_docs_dir
from app.ai.knowledge_base import resolve_knowledge_base_dir
from app.ai.rag.chunking import chunk_markdown_files, chunk_markdown_tree
from app.ai.rag.corpus import INTERNAL_CORPUS, SUPPORT_CORPUS
from app.ai.rag.store import VectorStoreError, upsert_chunks


class IngestError(Exception):
    pass


def ingest_knowledge_base() -> dict[str, int]:
    kb_dir = resolve_knowledge_base_dir()
    if not kb_dir.is_dir():
        raise IngestError(f"Knowledge base directory not found: {kb_dir}")

    chunks = chunk_markdown_files(kb_dir)
    if not chunks:
        raise IngestError("No markdown chunks produced from knowledge base")

    texts = [chunk.text for chunk in chunks]
    try:
        embeddings = embed_texts(texts)
    except EmbeddingError as exc:
        raise IngestError(str(exc)) from exc

    if len(embeddings) != len(chunks):
        raise IngestError("Embedding count mismatch")

    ids = [chunk.chunk_id for chunk in chunks]
    metadatas = [
        {
            "source": chunk.source,
            "document_type": chunk.document_type,
            "synthetic": str(chunk.synthetic).lower(),
        }
        for chunk in chunks
    ]

    try:
        written = upsert_chunks(
            ids=ids,
            documents=texts,
            embeddings=embeddings,
            metadatas=metadatas,
            corpus=SUPPORT_CORPUS,
        )
    except VectorStoreError as exc:
        raise IngestError(str(exc)) from exc

    file_names = {chunk.chunk_id.rsplit(":", 1)[0] for chunk in chunks}
    return {"documents": len(file_names), "chunks": written, "corpus": SUPPORT_CORPUS}


def ingest_internal_docs() -> dict[str, int | str]:
    docs_dir = resolve_internal_docs_dir()
    if not docs_dir.is_dir():
        raise IngestError(f"Internal docs directory not found: {docs_dir}")

    chunks = chunk_markdown_tree(docs_dir, synthetic=False)
    if not chunks:
        raise IngestError("No markdown chunks produced from internal docs")

    texts = [chunk.text for chunk in chunks]
    try:
        embeddings = embed_texts(texts)
    except EmbeddingError as exc:
        raise IngestError(str(exc)) from exc

    if len(embeddings) != len(chunks):
        raise IngestError("Embedding count mismatch")

    ids = [chunk.chunk_id for chunk in chunks]
    metadatas = [
        {
            "source": chunk.source,
            "document_type": chunk.document_type,
            "synthetic": str(chunk.synthetic).lower(),
            "corpus": INTERNAL_CORPUS,
        }
        for chunk in chunks
    ]

    try:
        written = upsert_chunks(
            ids=ids,
            documents=texts,
            embeddings=embeddings,
            metadatas=metadatas,
            corpus=INTERNAL_CORPUS,
        )
    except VectorStoreError as exc:
        raise IngestError(str(exc)) from exc

    file_names = {chunk.chunk_id.rsplit(":", 1)[0] for chunk in chunks}
    return {"documents": len(file_names), "chunks": written, "corpus": INTERNAL_CORPUS}


def ingest_all_assistant_corpora() -> dict[str, int | dict[str, int | str | bool]]:
    """Ingest customer help KB; also ingest internal phase docs when available."""
    support = ingest_knowledge_base()
    internal: dict[str, int | str | bool] = {
        "documents": 0,
        "chunks": 0,
        "ingested": False,
    }
    try:
        internal_stats = ingest_internal_docs()
        internal = {
            "documents": internal_stats["documents"],
            "chunks": internal_stats["chunks"],
            "ingested": True,
            "corpus": internal_stats["corpus"],
        }
    except IngestError as exc:
        internal["error"] = str(exc)

    support_docs = int(support["documents"])
    support_chunks = int(support["chunks"])
    internal_docs = int(internal["documents"]) if internal.get("ingested") else 0
    internal_chunks = int(internal["chunks"]) if internal.get("ingested") else 0

    return {
        "documents": support_docs + internal_docs,
        "chunks": support_chunks + internal_chunks,
        "support": support,
        "internal": internal,
    }
