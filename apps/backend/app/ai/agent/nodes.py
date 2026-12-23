from typing import Any

from langchain_core.runnables import RunnableConfig

from app.ai.agent.assignee import assignee_uuid, resolve_assignee_by_name
from app.ai.agent.ticket_context import resolve_ticket_ref
from app.ai.agent.execute import execute_pending_action
from app.ai.agent.intent import (
    classify_message,
    parse_assign_ticket_json,
    parse_create_ticket_json,
    parse_update_description_json,
    parse_update_status_json,
)
from app.ai.agent.pending import (
    PendingWriteKind,
    build_assign_ticket_pending,
    build_create_ticket_pending,
    build_update_description_pending,
    build_update_status_pending,
    clear_pending_action,
    get_pending_action,
    save_pending_action,
)
from app.ai.agent.runtime import AgentRuntime
from app.ai.agent.state import ChaserGraphState
from app.ai.mcp.context import format_ticket_tool_context
from app.ai.mcp.tools import resolve_ticket_id, run_ticket_lookups, tool_status_line
from app.ai.mcp.citations import ticket_tool_citation
from app.ai.prompts import build_system_prompt
from app.ai.rag.citations import to_assistant_citation
from app.ai.rag.corpus import INTERNAL_CORPUS, normalize_corpus
from app.ai.rag.retrieve import format_context_block, retrieve_context
from app.ai.rag.status import rag_corpus_ready
from app.core.config import settings
from app.core.exceptions import AppException, NotFoundError
from app.core.exceptions import InvalidStatusTransitionError
from app.models.enums import TicketStatus, UserRole
from app.services.ticket_state_machine import get_allowed_transitions, validate_status_transition
from app.utils.ticket_display import ticket_display_id


def _runtime(config: RunnableConfig) -> AgentRuntime:
    return config["configurable"]["runtime"]


def entry_router(state: ChaserGraphState) -> str:
    if state.get("confirm_action_id"):
        return "confirm"
    if state.get("cancel_pending"):
        return "cancel"
    return "classify"


def node_route(state: ChaserGraphState, config: RunnableConfig) -> dict[str, Any]:
    message = state["message"]
    route, enable_rag, enable_mcp, write_intent, write_kind = classify_message(message)
    rt = _runtime(config)
    return {
        "route": route,
        "enable_rag": enable_rag,
        "enable_mcp": enable_mcp,
        "write_intent": write_intent,
        "write_kind": write_kind,
        "conversation_summary": rt.conversation.summary,
        "tool_status": [],
        "citations": [],
        "retrieved": [],
        "tool_results": [],
    }


def node_gather(state: ChaserGraphState, config: RunnableConfig) -> dict[str, Any]:
    rt = _runtime(config)
    message = state["message"]
    tool_results = run_ticket_lookups(rt.tickets, rt.user, message) if state.get("enable_mcp") else []
    tool_status = [tool_status_line(r) for r in tool_results]
    ticket_tool_context = format_ticket_tool_context(tool_results) if tool_results else None

    rag_corpus = normalize_corpus(state.get("rag_corpus"))
    retrieved = []
    context_block = None
    use_rag = state.get("enable_rag") or rag_corpus == INTERNAL_CORPUS
    if use_rag and rag_corpus_ready(rag_corpus):
        retrieved = retrieve_context(message, corpus=rag_corpus)
        context_block = format_context_block(retrieved) if retrieved else None

    prior_messages = rt.memory.maybe_compress_history(rt.conversation, rt.client)
    history_turns = rt.memory.build_llm_turns(prior_messages)

    citations: list[dict[str, Any]] = []
    if retrieved:
        citations.extend(
            [
                to_assistant_citation(chunk, origin="rag").model_dump(by_alias=True)
                for chunk in retrieved[: settings.rag_top_k]
            ]
        )
    for result in tool_results:
        citation = ticket_tool_citation(result)
        if citation is not None:
            citations.append(citation.model_dump(by_alias=True))

    return {
        "tool_results": tool_results,
        "tool_status": tool_status,
        "ticket_tool_context": ticket_tool_context,
        "retrieved": retrieved,
        "context_block": context_block,
        "history_turns": history_turns,
        "citations": citations,
    }


_CREATE_EXTRACT_PROMPT = """Extract a support ticket draft from the user message as JSON only:
{"title": "...", "description": "...", "priority": "low|medium|high|critical"}
Title min 3 chars; description min 10 chars. Use medium priority if unsure."""

_STATUS_EXTRACT_PROMPT = """Extract a ticket status change from the user message as JSON only:
{"ticketRef": "8463 or TCK-8463 or uuid or null", "status": "open|in_progress|resolved|closed|cancelled"}
Use ticketRef when the user names a ticket; if they say "it" or "this ticket", set ticketRef to null."""

_DESCRIPTION_EXTRACT_PROMPT = """Extract a ticket description update from the user message as JSON only:
{"ticketRef": "8463 or TCK-8463 or uuid", "description": "new full description text"}
Description min 10 characters."""

_ASSIGN_EXTRACT_PROMPT = """Extract a ticket assignment from the user message as JSON only:
{"ticketRef": "8463 or TCK-8463 or uuid", "assigneeName": "person name"}
assigneeName is who should own the ticket."""


def _existing_pending_reply(rt: AgentRuntime, existing: dict[str, Any], state: ChaserGraphState) -> dict[str, Any]:
    return {
        "skip_llm": True,
        "reply": (
            "You already have a change waiting — use **Confirm** or **Cancel** "
            "on the card below before starting another."
        ),
        "pending_action": existing,
        "tool_status": state.get("tool_status", []),
    }


def _resolve_ticket_response(rt: AgentRuntime, message: str, ticket_ref: str | None):
    ref = resolve_ticket_ref(
        explicit_ref=ticket_ref,
        message=message,
        memory=rt.memory,
        conversation_id=rt.conversation.id,
    )
    if not ref:
        return None, (
            "Which ticket should I change? Use the display number (**8463**), **TCK-8463**, or the ticket UUID — "
            "or ask about a ticket first, then say “move **it** to open”."
        )
    ticket_id = resolve_ticket_id(rt.tickets, rt.user, ref)
    if ticket_id is None:
        return None, f"I couldn't find a ticket matching **{ref}** that you can access."
    try:
        return rt.tickets.get_ticket(rt.user, ticket_id), None
    except NotFoundError:
        return None, f"I couldn't find a ticket matching **{ref}** that you can access."


def node_propose_write(state: ChaserGraphState, config: RunnableConfig) -> dict[str, Any]:
    if not state.get("write_intent"):
        return {}
    rt = _runtime(config)
    existing = get_pending_action(rt.conversation)
    if existing:
        return _existing_pending_reply(rt, existing, state)

    write_kind = state.get("write_kind") or PendingWriteKind.CREATE_TICKET.value
    message = state["message"]

    if write_kind == PendingWriteKind.CREATE_TICKET.value:
        return _propose_create(rt, state, message)
    if write_kind == PendingWriteKind.UPDATE_STATUS.value:
        return _propose_status(rt, state, message)
    if write_kind == PendingWriteKind.UPDATE_DESCRIPTION.value:
        return _propose_description(rt, state, message)
    if write_kind == PendingWriteKind.ASSIGN_TICKET.value:
        return _propose_assign(rt, state, message)
    return {"reply": "I don't know how to apply that change yet.", "skip_llm": True}


def _propose_create(rt: AgentRuntime, state: ChaserGraphState, message: str) -> dict[str, Any]:
    raw = rt.client.complete(
        [
            {"role": "system", "content": _CREATE_EXTRACT_PROMPT},
            {"role": "user", "content": message},
        ]
    )
    fields = parse_create_ticket_json(raw)
    if fields is None:
        return {
            "reply": (
                "I can create a ticket for you, but I need a clearer **title** and **description**. "
                "Try: “Create a ticket: VPN drops overnight for remote staff.”"
            ),
            "skip_llm": True,
            "tool_status": state.get("tool_status", []),
        }

    pending = build_create_ticket_pending(**fields)
    save_pending_action(rt.db, rt.conversation, pending)
    title = fields["title"]
    reply = (
        f"I drafted a ticket **{title}** ({fields['priority']} priority). "
        "Review it below and tap **Confirm** to create it in TicketFlow, or **Cancel** to discard."
    )
    return {
        "skip_llm": True,
        "reply": reply,
        "pending_action": pending,
        "tool_status": state.get("tool_status", [])
        + ["Proposed create ticket — awaiting your confirmation"],
    }


def _propose_status(rt: AgentRuntime, state: ChaserGraphState, message: str) -> dict[str, Any]:
    raw = rt.client.complete(
        [
            {"role": "system", "content": _STATUS_EXTRACT_PROMPT},
            {"role": "user", "content": message},
        ]
    )
    fields = parse_update_status_json(raw)
    if fields is None:
        return {
            "reply": "Tell me the **status** you want (open, in_progress, resolved, closed).",
            "skip_llm": True,
            "tool_status": state.get("tool_status", []),
        }
    ticket, err = _resolve_ticket_response(rt, message, fields["ticket_ref"] or None)
    if err:
        return {"reply": err, "skip_llm": True, "tool_status": state.get("tool_status", [])}
    assert ticket is not None
    if rt.user.role == UserRole.USER and ticket.created_by_id != rt.user.id:
        return {
            "reply": "You can change status only on **tickets you created** (agents can update any visible ticket).",
            "skip_llm": True,
            "tool_status": state.get("tool_status", []),
        }

    display = ticket_display_id(ticket.id)
    if ticket.status.value == fields["status"]:
        return {
            "reply": (
                f"**{display}** ({ticket.title}) is already **{ticket.status.value}** — "
                "no status change is needed."
            ),
            "skip_llm": True,
            "tool_status": state.get("tool_status", []),
        }

    target_status = TicketStatus(fields["status"])
    try:
        validate_status_transition(ticket.status, target_status)
    except InvalidStatusTransitionError:
        allowed = get_allowed_transitions(ticket.status)
        if allowed:
            options = ", ".join(f"**{s.value}**" for s in allowed)
            reply = (
                f"**{display}** can't go from **{ticket.status.value}** to **{fields['status']}** — "
                f"tickets only move forward in the workflow. From **{ticket.status.value}** "
                f"you can move to: {options}."
            )
        else:
            reply = (
                f"**{display}** is **{ticket.status.value}** and can't be changed to another status."
            )
        return {
            "reply": reply,
            "skip_llm": True,
            "tool_status": state.get("tool_status", []),
        }

    pending = build_update_status_pending(
        ticket_id=str(ticket.id),
        ticket_display_id=display,
        ticket_title=ticket.title,
        current_status=ticket.status.value,
        new_status=fields["status"],
    )
    save_pending_action(rt.db, rt.conversation, pending)
    reply = (
        f"Change **{display}** ({ticket.title}) status from "
        f"**{ticket.status.value}** → **{fields['status']}**? Confirm below."
    )
    return {
        "skip_llm": True,
        "reply": reply,
        "pending_action": pending,
        "tool_status": state.get("tool_status", []) + ["Proposed status change — awaiting confirmation"],
    }


def _propose_description(rt: AgentRuntime, state: ChaserGraphState, message: str) -> dict[str, Any]:
    raw = rt.client.complete(
        [
            {"role": "system", "content": _DESCRIPTION_EXTRACT_PROMPT},
            {"role": "user", "content": message},
        ]
    )
    fields = parse_update_description_json(raw)
    ticket, err = _resolve_ticket_response(
        rt, message, (fields["ticket_ref"] or None) if fields else None
    )
    if fields is not None and not fields.get("ticket_ref") and ticket is not None:
        pass
    if fields is None:
        err = "I need the new **description** text (at least 10 characters)."
    if err or fields is None:
        return {
            "reply": err or "I need the new **description** text (at least 10 characters).",
            "skip_llm": True,
            "tool_status": state.get("tool_status", []),
        }
    assert ticket is not None

    display = ticket_display_id(ticket.id)
    pending = build_update_description_pending(
        ticket_id=str(ticket.id),
        ticket_display_id=display,
        ticket_title=ticket.title,
        new_description=fields["description"],
    )
    save_pending_action(rt.db, rt.conversation, pending)
    preview = fields["description"] if len(fields["description"]) <= 120 else f"{fields['description'][:117]}…"
    reply = f"Update description on **{display}** ({ticket.title})?\n\n{preview}"
    return {
        "skip_llm": True,
        "reply": reply,
        "pending_action": pending,
        "tool_status": state.get("tool_status", [])
        + ["Proposed description update — awaiting confirmation"],
    }


def _propose_assign(rt: AgentRuntime, state: ChaserGraphState, message: str) -> dict[str, Any]:
    raw = rt.client.complete(
        [
            {"role": "system", "content": _ASSIGN_EXTRACT_PROMPT},
            {"role": "user", "content": message},
        ]
    )
    fields = parse_assign_ticket_json(raw)
    ticket, err = _resolve_ticket_response(
        rt, message, (fields["ticket_ref"] or None) if fields else None
    )
    if fields is None:
        err = "Who should I assign this to? Mention their **name**."
    if err or fields is None:
        return {
            "reply": err or "Who should I assign this to? Mention their **name**.",
            "skip_llm": True,
            "tool_status": state.get("tool_status", []),
        }
    assert ticket is not None
    if rt.user.role == UserRole.USER and ticket.created_by_id != rt.user.id:
        return {
            "reply": "You can assign only **tickets you created** (agents and admins can assign any ticket).",
            "skip_llm": True,
            "tool_status": state.get("tool_status", []),
        }

    assignee, assignee_err = resolve_assignee_by_name(rt.db, fields["assignee_name"])
    if assignee_err:
        return {
            "reply": assignee_err,
            "skip_llm": True,
            "tool_status": state.get("tool_status", []),
        }
    assert assignee is not None

    display = ticket_display_id(ticket.id)
    pending = build_assign_ticket_pending(
        ticket_id=str(ticket.id),
        ticket_display_id=display,
        ticket_title=ticket.title,
        assignee_id=assignee_uuid(assignee),
        assignee_name=assignee.name,
    )
    save_pending_action(rt.db, rt.conversation, pending)
    reply = f"Assign **{display}** ({ticket.title}) to **{assignee.name}**? Confirm below."
    return {
        "skip_llm": True,
        "reply": reply,
        "pending_action": pending,
        "tool_status": state.get("tool_status", []) + ["Proposed assignment — awaiting confirmation"],
    }


def node_compose_reply(state: ChaserGraphState, config: RunnableConfig) -> dict[str, Any]:
    if state.get("skip_llm") and state.get("reply"):
        return {}
    rt = _runtime(config)
    llm_messages: list[dict[str, str]] = [
        {
            "role": "system",
            "content": build_system_prompt(
                state.get("context_block"),
                ticket_tool_context=state.get("ticket_tool_context"),
                conversation_memory=state.get("conversation_summary"),
                internal_docs=normalize_corpus(state.get("rag_corpus")) == INTERNAL_CORPUS,
            ),
        },
        *state.get("history_turns", []),
        {"role": "user", "content": state["message"]},
    ]
    reply = rt.client.complete(llm_messages)
    return {"reply": reply}


def node_confirm(state: ChaserGraphState, config: RunnableConfig) -> dict[str, Any]:
    rt = _runtime(config)
    pending = get_pending_action(rt.conversation)
    if pending is None:
        return {"reply": "There is no pending action to confirm.", "skip_llm": True}

    action_id = state.get("confirm_action_id")
    if not action_id or str(pending.get("actionId")) != str(action_id):
        return {
            "reply": "That confirmation link is outdated. Check the latest draft card or ask again.",
            "skip_llm": True,
            "pending_action": pending,
        }

    try:
        reply, tool_status, citations = execute_pending_action(rt, pending)
    except AppException as exc:
        if exc.code == "INVALID_TRANSITION":
            clear_pending_action(rt.db, rt.conversation)
            pending_after = None
        else:
            pending_after = pending
        return {
            "reply": exc.message,
            "skip_llm": True,
            "pending_action": pending_after,
            "tool_status": state.get("tool_status", []),
        }

    clear_pending_action(rt.db, rt.conversation)
    return {
        "reply": reply,
        "skip_llm": True,
        "pending_action": None,
        "tool_status": tool_status,
        "citations": citations,
    }


def node_cancel(state: ChaserGraphState, config: RunnableConfig) -> dict[str, Any]:
    rt = _runtime(config)
    pending = get_pending_action(rt.conversation)
    if pending is None:
        return {"reply": "Nothing to cancel.", "skip_llm": True}
    clear_pending_action(rt.db, rt.conversation)
    return {
        "reply": "Cancelled — the pending change was discarded.",
        "skip_llm": True,
        "pending_action": None,
        "tool_status": ["Cancelled pending assistant action"],
    }