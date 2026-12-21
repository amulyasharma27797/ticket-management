from app.ai.embeddings import EmbeddingError, embed_texts
from app.ai.knowledge_base import resolve_knowledge_base_dir
from app.ai.rag.chunking import chunk_markdown_files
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
        )
    except VectorStoreError as exc:
        raise IngestError(str(exc)) from exc

    file_names = {chunk.chunk_id.rsplit(":", 1)[0] for chunk in chunks}
    return {"documents": len(file_names), "chunks": written}
