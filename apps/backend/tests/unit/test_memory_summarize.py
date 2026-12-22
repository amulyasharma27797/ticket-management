from app.ai.memory.summarize import merge_summary


def test_merge_summary_appends_new_part() -> None:
    result = merge_summary("User asked about P1 SLA.", "They also asked about TCK-1001.")
    assert "P1 SLA" in result
    assert "TCK-1001" in result