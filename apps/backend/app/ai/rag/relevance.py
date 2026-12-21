"""Dynamic RAG relevance thresholds from query shape (no phrase blocklists)."""


def max_distance_for_query(query: str, *, base_max: float) -> float:
    """
    Shorter/vaguer queries require stronger vector similarity before we attach KB context.

    Chroma collection uses cosine distance (0 = identical, higher = weaker).
    """
    text = " ".join(query.strip().split())
    if not text:
        return 0.0

    token_count = len(text.split())
    char_count = len(text)

    if token_count <= 2 and char_count <= 14:
        return min(base_max, 0.28)
    if token_count <= 4 and char_count <= 32:
        return min(base_max, 0.38)
    return base_max