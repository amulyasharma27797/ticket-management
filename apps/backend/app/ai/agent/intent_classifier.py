import json
import re
from dataclasses import dataclass
from typing import Literal

from app.ai.agent.intent import WriteKind, classify_message, detect_ticket_list
from app.ai.llm import LLMClient

IntentLabel = Literal[
    "chat",
    "policy_question",
    "ticket_lookup",
    "create_ticket",
    "update_description",
    "update_status",
    "assign_ticket",
]

_WRITE_INTENTS: frozenset[str] = frozenset(
    {"create_ticket", "update_description", "update_status", "assign_ticket"}
)

_CLASSIFY_SYSTEM = """You are the routing brain for Chaser, a support-ticket assistant.

Given the recent conversation and the latest user message, output a single JSON object (no markdown):
{
  "intent": "chat" | "policy_question" | "ticket_lookup" | "ticket_list" | "create_ticket" | "update_description" | "update_status" | "assign_ticket",
  "needs_rag": boolean,
  "needs_ticket_tools": boolean,
  "ticket_ref": string or null,
  "list_scope": "created_by_me" | "assigned_to_me" | "involving" | "created_by" | "assigned_to" | null,
  "list_user_hint": string or null
}

Guidelines:
- Use full thread context. Short follow-ups ("can you update it?", "you can do that right?") refer to tickets and goals already discussed.
- When the user wants to change a ticket (description, status, assignee) or confirms they want that, pick the matching update_* or assign intent.
- create_ticket only when they want a new ticket filed.
- ticket_lookup for status/questions about one specific ticket without applying a write.
- ticket_list when the user wants a list of tickets (e.g. what they created, assigned to them, or involving a teammate). Set list_scope and list_user_hint accordingly; use created_by_me / assigned_to_me when they mean themselves.
- policy_question for SLA, process, how-to from policies — not live ticket mutations.
- chat for greetings or general help when no ticket action or lookup is implied.
- needs_ticket_tools when live ticket data is needed (lookup or before a write).
- needs_rag when policy/product how-to text would help and no write is requested.
- ticket_ref: TCK-number from the message or the ticket this thread is about; null only if no ticket is involved.

Do not list every phrasing users might use — infer intent from context."""


@dataclass(frozen=True)
class TurnClassification:
    route: str
    enable_rag: bool
    enable_mcp: bool
    write_intent: bool
    write_kind: WriteKind | None
    context_ticket_ref: str | None
    ticket_list: bool
    list_scope: str | None
    list_user_hint: str | None
    source: Literal["llm", "rules"]


def _strip_json_fence(raw: str) -> str:
    text = raw.strip()
    if text.startswith("```"):
        text = re.sub(r"^```\w*\n?", "", text)
        text = re.sub(r"\n?```$", "", text)
    return text.strip()


def _parse_llm_classification(raw: str) -> dict | None:
    try:
        data = json.loads(_strip_json_fence(raw))
    except json.JSONDecodeError:
        return None
    return data if isinstance(data, dict) else None


def _intent_to_write_kind(intent: str) -> WriteKind | None:
    if intent in _WRITE_INTENTS:
        return intent  # type: ignore[return-value]
    return None


def _route_label(intent: str, write_kind: WriteKind | None) -> str:
    if write_kind:
        return "write_probe"
    if intent == "ticket_list":
        return "ticket_list"
    if intent == "policy_question":
        return "policy"
    if intent == "ticket_lookup":
        return "ticket_lookup"
    if intent == "chat":
        return "chat"
    return "general"


def classify_turn(
    client: LLMClient,
    *,
    message: str,
    history_turns: list[dict[str, str]],
    conversation_summary: str | None,
    context_ticket_ref: str | None,
    pending_action_kind: str | None,
) -> TurnClassification:
    llm_result = _classify_with_llm(
        client,
        message=message,
        history_turns=history_turns,
        conversation_summary=conversation_summary,
        context_ticket_ref=context_ticket_ref,
        pending_action_kind=pending_action_kind,
    )
    if llm_result is not None:
        return llm_result

    route, enable_rag, enable_mcp, write_intent, write_kind = classify_message(
        message,
        context_ticket_ref=context_ticket_ref,
    )
    list_scope, list_hint = detect_ticket_list(message)
    ticket_list = list_scope is not None
    if ticket_list:
        route = "ticket_list"
        enable_mcp = True

    return TurnClassification(
        route=route,
        enable_rag=enable_rag,
        enable_mcp=enable_mcp,
        write_intent=write_intent,
        write_kind=write_kind,
        context_ticket_ref=context_ticket_ref,
        ticket_list=ticket_list,
        list_scope=list_scope,
        list_user_hint=list_hint,
        source="rules",
    )


def _classify_with_llm(
    client: LLMClient,
    *,
    message: str,
    history_turns: list[dict[str, str]],
    conversation_summary: str | None,
    context_ticket_ref: str | None,
    pending_action_kind: str | None,
) -> TurnClassification | None:
    user_parts: list[str] = []
    summary = (conversation_summary or "").strip()
    if summary:
        user_parts.append(f"Conversation summary:\n{summary}")
    if context_ticket_ref:
        user_parts.append(f"Ticket most recently discussed in thread: {context_ticket_ref}")
    if pending_action_kind:
        user_parts.append(f"Pending confirm card awaiting user: {pending_action_kind}")
    if history_turns:
        lines = [f"{t['role']}: {t['content']}" for t in history_turns[-8:] if t.get("content")]
        if lines:
            user_parts.append("Recent turns:\n" + "\n".join(lines))
    user_parts.append(f"Latest user message:\n{message.strip()}")

    raw = client.complete(
        [
            {"role": "system", "content": _CLASSIFY_SYSTEM},
            {"role": "user", "content": "\n\n".join(user_parts)},
        ]
    )
    data = _parse_llm_classification(raw)
    if not data:
        return None

    intent = str(data.get("intent", "chat")).strip().lower()
    valid_intents = {
        "chat",
        "policy_question",
        "ticket_lookup",
        "ticket_list",
        "create_ticket",
        "update_description",
        "update_status",
        "assign_ticket",
    }
    if intent not in valid_intents:
        return None

    write_kind = _intent_to_write_kind(intent)
    list_scope = data.get("list_scope")
    list_scope_str = (
        str(list_scope).strip().lower()
        if list_scope not in (None, "", "null")
        else None
    )
    list_hint = data.get("list_user_hint")
    list_hint_str = str(list_hint).strip() if list_hint not in (None, "", "null") else None
    ticket_list = intent == "ticket_list" or list_scope_str is not None
    ticket_ref = data.get("ticket_ref")
    ref = str(ticket_ref).strip() if ticket_ref not in (None, "", "null") else None
    if not ref:
        ref = context_ticket_ref

    enable_mcp = bool(data.get("needs_ticket_tools")) or write_kind is not None or ticket_list
    enable_rag = bool(data.get("needs_rag")) or (write_kind == "create_ticket")
    if write_kind and write_kind != "create_ticket":
        enable_rag = bool(data.get("needs_rag"))
    if ticket_list and not list_scope_str:
        list_scope_str = "involving"

    return TurnClassification(
        route=_route_label("ticket_list" if ticket_list else intent, write_kind),
        enable_rag=enable_rag,
        enable_mcp=enable_mcp,
        write_intent=write_kind is not None,
        write_kind=write_kind,
        context_ticket_ref=ref,
        ticket_list=ticket_list,
        list_scope=list_scope_str,
        list_user_hint=list_hint_str,
        source="llm",
    )
