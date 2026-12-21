from app.ai.rag.chunking import chunk_markdown_document


def test_chunk_markdown_splits_on_headings() -> None:
    content = "# Title\n\nIntro paragraph with enough characters to keep.\n\n## Section A\n\nDetail A with sufficient length for retrieval testing.\n\n## Section B\n\nDetail B also long enough to survive minimum chunk filter.\n"
    chunks = chunk_markdown_document("01_policy.md", content)
    assert len(chunks) >= 2
    assert all(chunk.source for chunk in chunks)
    assert all(len(chunk.text) >= 40 for chunk in chunks)
