from unittest.mock import MagicMock

from app.ai.agent.intent_classifier import classify_turn


def test_llm_classifier_uses_context_for_follow_up() -> None:
    client = MagicMock()
    client.complete.return_value = """
    {"intent": "update_description", "needs_rag": false, "needs_ticket_tools": true, "ticket_ref": "TCK-1002"}
    """
    result = classify_turn(
        client,
        message="you can update the ticket, right?",
        history_turns=[
            {"role": "user", "content": "Update TCK-1002 with Amdahl's law notes"},
            {"role": "assistant", "content": "I need the full description text."},
        ],
        conversation_summary=None,
        context_ticket_ref="TCK-1002",
        pending_action_kind=None,
    )
    assert result.source == "llm"
    assert result.write_kind == "update_description"
    assert result.write_intent is True
    assert result.enable_mcp is True


def test_falls_back_to_rules_when_llm_json_invalid() -> None:
    client = MagicMock()
    client.complete.return_value = "not json"
    result = classify_turn(
        client,
        message="Create a ticket about VPN drops",
        history_turns=[],
        conversation_summary=None,
        context_ticket_ref=None,
        pending_action_kind=None,
    )
    assert result.source == "rules"
    assert result.write_kind == "create_ticket"
