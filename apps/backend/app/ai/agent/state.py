from typing import Any, TypedDict


class ChaserGraphState(TypedDict, total=False):
    message: str
    confirm_action_id: str | None
    cancel_pending: bool
    rag_corpus: str
    route: str
    enable_rag: bool
    enable_mcp: bool
    write_intent: bool
    write_kind: str | None
    context_ticket_ref: str | None
    ticket_list: bool
    list_scope: str | None
    list_user_hint: str | None
    context_block: str | None
    ticket_tool_context: str | None
    history_turns: list[dict[str, str]]
    conversation_summary: str | None
    retrieved: list[Any]
    tool_results: list[Any]
    reply: str
    tool_status: list[str]
    citations: list[dict[str, Any]]
    pending_action: dict[str, Any] | None
    skip_llm: bool
