from app.ai.rag.citations import citation_heading, citation_one_liner, to_assistant_citation
from app.ai.rag.retrieve import RetrievedChunk


def test_citation_heading_from_section_label() -> None:
    assert citation_heading("02_priority_and_sla.md — Priority and SLA") == "Priority and SLA"


def test_citation_heading_from_filename_only() -> None:
    assert citation_heading("02_priority_and_sla.md") == "Priority And Sla"


def test_citation_one_liner_skips_markdown_heading() -> None:
    text = "# Title\n\nThese are fictional assessment values, not real company commitments."
    assert citation_one_liner(text).startswith("These are fictional")


def test_to_assistant_citation_shape() -> None:
    cite = to_assistant_citation(
        RetrievedChunk(
            source="07_faq.md — Reset password",
            text="## Reset password\n\nUse the forgot password link on the login page.",
            distance=0.1,
        )
    )
    assert cite.source == "Reset password"
    assert "forgot password" in cite.excerpt.lower()
    assert cite.origin == "rag"
    assert not cite.excerpt.endswith("…")
    assert "…" not in cite.excerpt


def test_citation_one_liner_skips_numbered_list_marker() -> None:
    text = "# Rag Evaluation Questions\n1. What is the difference between Resolved and Closed?"
    excerpt = citation_one_liner(text)
    assert excerpt.startswith("What is the difference")
    assert excerpt != "1."


def test_citation_one_liner_no_ellipsis_on_long_line() -> None:
    long = "Word " * 40
    line = long.strip()
    excerpt = citation_one_liner(line)
    assert "…" not in excerpt
    assert len(excerpt) <= 200
    assert excerpt.endswith("Word")
