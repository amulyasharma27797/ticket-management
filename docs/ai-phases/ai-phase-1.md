# AI Phase 1 — LLM and authenticated chat

## What it does

Signed-in users open **`/assistant`** in the web app (or call `POST /api/v1/assistant/chat`) and receive a single reply from the configured LLM. A system prompt sets support-assistant boundaries; no RAG, MCP, or server-side persistence yet (UI keeps messages in the browser for this phase). See [incremental-ui.md](incremental-ui.md).

## Why it is required

C2 **Pillar 1** is a working LLM integration behind the app’s auth. Chat must exist before retrieval, tools, and memory can extend the same endpoint.

**Data rules (unchanged):** live tickets are not sent to the model in this phase except what the user types in the message.

## Steps we took

1. Synced `main`; branched `cursor/aiphase-1-llm`.
2. Added `app/ai/llm.py` (OpenAI + Gemini HTTP clients via `httpx`), `prompts.py`, `chat_service.py`, request/response schemas.
3. Extended `app/ai/router.py` with `POST /assistant/chat` using `get_current_user`.
4. Handled missing `LLM_API_KEY` (503) and provider failures (502); integration tests with mocked LLM.
5. Added frontend `AssistantPage`, popup (`AssistantChatPanel` + right-rail launcher), `api/assistant.ts`, nav link; Vitest for client.
6. Updated README and this doc before merge.

## Working example (layman flow)

```mermaid
sequenceDiagram
  participant User
  participant Client as Web app or curl
  participant API as FastAPI assistant router
  participant Auth as Auth JWT deps
  participant Chat as ChatService
  participant LLM as LLM provider HTTP API

  User->>Client: Type message while logged in
  Client->>API: POST /api/v1/assistant/chat plus Bearer token
  API->>Auth: Validate token
  alt Missing or invalid token
    Auth-->>Client: 401 UNAUTHORIZED
  end
  Auth-->>API: Current user
  API->>Chat: chat user, message
  alt LLM_API_KEY not set
    Chat-->>Client: 503 SERVICE_UNAVAILABLE
  end
  Chat->>LLM: system prompt plus user message
  alt Provider error
    LLM-->>Client: 502 LLM_ERROR
  end
  LLM-->>Chat: Assistant text
  Chat-->>API: reply, model, provider
  API-->>Client: success envelope with data
  Client-->>User: Show reply
```

The customer asks a general support question while logged in; the API validates JWT, builds system plus user messages, calls the language model when configured, and returns the reply in the standard JSON envelope (or 401 / 503 / 502 as above).

## Metadata

| Field | Value |
|-------|--------|
| **Branch** | `cursor/aiphase-1-llm` |
| **PR** | [#17](https://github.com/amulyasharma27797/ticket-management/pull/17) |
| **Status** | Complete |
| **C2 scenarios** | Foundation for LLM-backed demos (full scenarios in Phase 2+) |
| **Key paths** | Backend: `app/ai/*` · Frontend: `pages/AssistantPage.tsx`, `api/assistant.ts` |
| **Tests** | `test_assistant_chat.py`, `assistant.test.ts`, manual `/assistant` |

### Definition of done

- [x] JWT required for chat
- [x] Gemini (default) and OpenAI providers via `LLM_PROVIDER` / `LLM_MODEL` / `LLM_API_KEY`
- [x] Tests mock LLM; CI does not need a real API key
- [x] `/assistant` UI wired to chat API
- [x] `ai-phase-1.md` complete before merge
