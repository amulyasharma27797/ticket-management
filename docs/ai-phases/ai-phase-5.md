# AI Phase 5 — Agent routing & confirmed writes

## What it does

Chaser orchestrates each turn with **LangGraph** (in-process, no LangSmith account):

1. **Route** — detect policy/RAG, ticket lookup (MCP read), or write intent (create ticket).
2. **Gather** — pull RAG chunks, MCP ticket context, and conversation memory as needed.
3. **Propose** — for create-ticket intent, the LLM extracts title/description/priority into a **draft** stored on the conversation.
4. **Confirm** — the UI shows a card; only after **Confirm** does the app call `TicketService` under the user’s JWT/RBAC.

Supported confirmed writes (MVP):

| Kind | Who can confirm | Fields |
|------|-----------------|--------|
| Create ticket | Any user | title, description, priority |
| Update description | Ticket editor (owner or agent/admin) | TCK ref + new description |
| Update status | Agent/admin, or **creator** of the ticket | TCK ref + new status |
| Assign ticket | Agent/admin only | TCK ref + assignee name (team lookup) |

Cancel clears the pending payload without writing.

## Why it is required

C2 expects an **agent** that can act on tickets, not only read docs and lookups. Human confirmation keeps writes safe and auditable before broader tool use in later phases.

**Data rules:** Memory ← `assistant_*` + `pending_action` JSON · RAG ← synthetic KB · MCP reads ← live tickets · writes ← confirmed create only.

## Key paths

| Area | Path |
|------|------|
| LangGraph | `app/ai/agent/graph.py`, `nodes.py`, `state.py` |
| Intent / drafts | `app/ai/agent/intent.py`, `pending.py` |
| Chat entry | `app/ai/chat_service.py` → `get_chaser_graph().invoke(...)` |
| API | `POST /assistant/chat` (`confirmActionId`, `cancelPendingAction`) |
| UI | `AssistantPendingAction.tsx`, `useAssistantChat` confirm/cancel |
| Migration | `migrations/versions/20261222_0003_assistant_pending_action.py` |

## Troubleshooting

After pulling this phase, rebuild the backend image (new `langgraph` deps) and run migrations:

```bash
docker compose build backend
docker compose up -d backend
docker compose exec backend bash -c "cd /app && alembic -c alembic.ini upgrade head"
```

If confirm fails with “outdated”, refresh the page so `conversationId` and the pending card match the server draft.

## Working example

```mermaid
sequenceDiagram
  participant UI
  participant API
  participant Graph as LangGraph
  participant DB
  participant Tickets
  UI->>API: POST /chat "Create a ticket: …"
  API->>Graph: route → gather → propose
  Graph->>DB: save pending_action draft
  API-->>UI: reply + pendingAction card
  UI->>API: POST /chat confirmActionId
  API->>Graph: confirm node
  Graph->>Tickets: create_ticket (RBAC)
  Graph->>DB: clear pending_action
  API-->>UI: TCK-#### created
```

## Metadata

| Field | Value |
|-------|--------|
| **Branch** | `cursor/aiphase-5-agent` |
| **PR** | [#21](https://github.com/amulyasharma27797/ticket-management/pull/21) |
| **Status** | Complete |
| **C2 scenarios** | Agent + ticket create with confirmation |
| **Key deps** | `langgraph`, `langchain-core` (library only) |