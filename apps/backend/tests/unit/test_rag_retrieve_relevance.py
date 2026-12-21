from unittest.mock import patch

from app.ai.rag.retrieve import retrieve_context


@patch("app.ai.rag.retrieve.query_chunks")
@patch("app.ai.rag.retrieve.embed_texts")
def test_retrieve_filters_chunks_above_distance_threshold(
    mock_embed: object,
    mock_query: object,
) -> None:
    mock_embed.return_value = [[0.1, 0.2]]
    mock_query.return_value = {
        "documents": [["doc-a", "doc-b"]],
        "metadatas": [[{"source": "a.md"}, {"source": "b.md"}]],
        "distances": [[0.2, 0.9]],
    }

    chunks = retrieve_context("anything", top_k=4)

    assert len(chunks) == 1
    assert chunks[0].source == "a.md"
    assert chunks[0].distance == 0.2


@patch("app.ai.rag.retrieve.query_chunks")
@patch("app.ai.rag.retrieve.embed_texts")
def test_retrieve_empty_when_all_chunks_are_weak_matches(
    mock_embed: object,
    mock_query: object,
) -> None:
    mock_embed.return_value = [[0.1, 0.2]]
    mock_query.return_value = {
        "documents": [["doc-a"]],
        "metadatas": [[{"source": "a.md"}]],
        "distances": [[0.95]],
    }

    assert retrieve_context("how are you", top_k=4) == []


@patch("app.ai.rag.retrieve.query_chunks")
@patch("app.ai.rag.retrieve.embed_texts")
def test_retrieve_empty_for_hi_when_only_weak_matches(
    mock_embed: object,
    mock_query: object,
) -> None:
    mock_embed.return_value = [[0.1, 0.2]]
    mock_query.return_value = {
        "documents": [["doc-a"]],
        "metadatas": [[{"source": "a.md"}]],
        "distances": [[0.4]],
    }

    assert retrieve_context("hi", top_k=4) == []