# AI Phase 3 — MCP ticket tools (in-process)

## What it does

When a signed-in user mentions a ticket **`TCK-####`** ref or a ticket **UUID**, Chaser runs **authorized ticket lookups** inside the FastAPI app (same rules as `TicketService`), injects JSON snapshots into the system prompt, and returns:

- Natural-language reply from the LLM
- **`tool_status`** lines in the chat UI (lookup summary)
- **`citations`** with `origin: "mcp"` when a ticket was found

No separate MCP server process — tools call PostgreSQL through existing services.

## Why it is required

C2 scenarios require **live ticket** answers (e.g. evaluation question 10) without embedding tickets in Chroma. RAG stays on synthetic markdown only.

**Data rules:** RAG ← synthetic KB · MCP ← live tickets via RBAC · Memory ← Phase 4.

## Key paths

| Area | Path |
|------|------|
| Tool dispatch | `app/ai/mcp/tools.py`, `app/ai/chat_service.py` |
| Display refs | `app/ai/mcp/refs.py` — `TCK-{1000 + uuid.int % 9000}` |
| Prompt context | `app/ai/mcp/context.py`, `app/ai/prompts.py` |
| UI | `AssistantToolStatus.tsx`, `tool_status` on chat API |

## Working example

1. User creates a ticket in the app.
2. Note **TCK-####** on the dashboard card or ticket detail page (`displayId` from the API).
3. Ask Chaser: *What is the status of ticket TCK-####?*
4. See a green **tool status** line and an MCP **Source** under the reply.

## Metadata

| Field | Value |
|-------|--------|
| **Branch** | `cursor/aiphase-3-mcp` |
| **Status** | Complete (in-process MCP) |
| **Tests** | `test_mcp_refs.py`, `test_assistant_mcp.py` |