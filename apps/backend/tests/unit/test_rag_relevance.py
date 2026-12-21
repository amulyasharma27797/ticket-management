from app.ai.rag.relevance import max_distance_for_query


def test_short_queries_use_stricter_threshold() -> None:
    assert max_distance_for_query("hi", base_max=0.48) <= 0.28
    assert max_distance_for_query("hello there", base_max=0.48) <= 0.28


def test_longer_support_queries_use_base_threshold() -> None:
    assert max_distance_for_query("What is the P1 SLA response target?", base_max=0.48) == 0.48