# AI Phase 4 — Conversation memory

## What it does

Chaser **remembers prior turns** in a server-side conversation (PostgreSQL), separate from RAG and live tickets. Each chat request:

1. Loads the user’s conversation (or creates one).
2. Injects a rolling **summary** of older turns when the thread grows long.
3. Sends recent message history + new user text to the LLM.
4. Persists user and assistant messages after each reply.

The UI loads history from `GET /assistant/conversation`, passes `conversationId` on chat, and **Clear chat** calls `POST /assistant/conversation/reset`.

## Why it is required

Multi-turn support (names, follow-ups, prior ticket questions) without stuffing tickets or KB docs into the vector store.

**Data rules:** Memory ← `assistant_*` tables · RAG ← synthetic KB · MCP ← live tickets.

## Key paths

| Area | Path |
|------|------|
| Models | `app/models/assistant_conversation.py` |
| Memory service | `app/ai/memory/service.py`, `summarize.py` |
| Chat wiring | `app/ai/chat_service.py` |
| API | `GET/POST /assistant/conversation*` |
| Migration | `migrations/versions/20261221_0002_assistant_memory.py` |

## Troubleshooting

If Chaser fails after upgrading to Phase 4, **restart the backend** so entrypoint runs `alembic upgrade head` (new `assistant_*` tables). For a local venv without Docker:

```bash
alembic -c alembic.ini upgrade head
```

Clear a stuck thread in the browser: **Clear** in chat, or remove `ticketflow-assistant-conversation-id` from session storage.

## Working example

```mermaid
sequenceDiagram
  participant UI
  participant API
  participant DB
  participant LLM
  UI->>API: POST /chat (message + conversationId)
  API->>DB: load messages + summary
  API->>LLM: system + history + user
  LLM-->>API: reply
  API->>DB: append user + assistant rows
  API-->>UI: reply + conversationId
```

## Metadata

| Field | Value |
|-------|--------|
| **Branch** | `cursor/aiphase-4-memory` |
| **PR** | [#20](https://github.com/amulyasharma27797/ticket-management/pull/20) |
| **Status** | Complete (merged) |
| **Tests** | `test_assistant_memory.py`, `test_memory_summarize.py` |