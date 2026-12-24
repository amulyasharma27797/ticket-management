from unittest.mock import MagicMock

from app.ai.agent.intent import detect_ticket_list
from app.ai.agent.intent_classifier import classify_turn


def test_detect_ticket_list_created_by_me() -> None:
    scope, hint = detect_ticket_list("Show tickets I created this week")
    assert scope == "created_by_me"
    assert hint is None


def test_detect_ticket_list_assigned_to_teammate() -> None:
    scope, hint = detect_ticket_list("List tickets assigned to Alice")
    assert scope == "assigned_to"
    assert hint == "Alice"


def test_detect_ticket_list_ignores_create_without_list_verb() -> None:
    assert detect_ticket_list("Create a ticket about VPN") == (None, None)


def test_llm_classifier_ticket_list() -> None:
    client = MagicMock()
    client.complete.return_value = """
    {"intent": "ticket_list", "needs_rag": false, "needs_ticket_tools": true,
     "ticket_ref": null, "list_scope": "assigned_to_me", "list_user_hint": null}
    """
    result = classify_turn(
        client,
        message="what tickets are assigned to me?",
        history_turns=[],
        conversation_summary=None,
        context_ticket_ref=None,
        pending_action_kind=None,
    )
    assert result.source == "llm"
    assert result.ticket_list is True
    assert result.route == "ticket_list"
    assert result.list_scope == "assigned_to_me"


def test_rules_fallback_ticket_list() -> None:
    client = MagicMock()
    client.complete.return_value = "not json"
    result = classify_turn(
        client,
        message="List my tickets",
        history_turns=[],
        conversation_summary=None,
        context_ticket_ref=None,
        pending_action_kind=None,
    )
    assert result.source == "rules"
    assert result.route == "ticket_list"
    assert result.list_scope == "involving"
