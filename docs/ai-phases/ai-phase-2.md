# AI Phase 2 — RAG over synthetic knowledge pack

## What it does

Chaser answers policy and how-to questions using **retrieved excerpts** from `data/support_assistant_rag_knowledge_base/` stored in **Chroma**. Chat responses include **citations** (source file + excerpt). Live tickets are still out of scope (MCP in Phase 3).

## Why it is required

C2 **Pillar 2 (RAG)** — grounded answers from synthetic KB only; abstain when context is insufficient.

**Data rules:** RAG ← synthetic markdown only · MCP ← live tickets later · Memory ← Phase 4.

## Steps we took

1. Synced `main` after AI Phase 1 merge; branched `cursor/aiphase-2-rag`.
2. Markdown chunking, Gemini/OpenAI embeddings, Chroma upsert/query (`app/ai/rag/`, `embeddings.py`).
3. `ChatService` retrieves top‑k chunks, injects context into system prompt, returns `citations`.
4. `POST /api/v1/assistant/ingest` (admin) loads the KB; health reports `rag.ready` and chunk count.
5. Frontend shows **Sources** under assistant bubbles; `incremental-ui.md` updated.

## Working example (layman flow)

```mermaid
sequenceDiagram
  participant Admin
  participant API
  participant Chroma
  participant User

  Admin->>API: POST /assistant/ingest (admin JWT)
  API->>Chroma: Upsert embedded chunks
  User->>API: POST /assistant/chat "What is our SLA?"
  API->>Chroma: Similarity search
  Chroma-->>API: Policy chunks
  API-->>User: Answer plus citations
```

## Metadata

| Field | Value |
|-------|--------|
| **Branch** | `cursor/aiphase-2-rag` |
| **PR** | [#18](https://github.com/amulyasharma27797/ticket-management/pull/18) |
| **Status** | Complete |
| **C2 scenarios** | Policy / FAQ grounded answers; unknown questions without hallucinated policy detail |
| **Key paths** | `app/ai/rag/`, `embeddings.py`, `AssistantChatPanel.tsx` (Sources) |
| **Tests** | `test_rag_chunking.py`, assistant integration tests |

### Definition of done

- [x] Chunk + ingest synthetic KB into Chroma
- [x] Chat retrieval + citations when `rag.ready`
- [x] Admin ingest endpoint
- [x] UI citations
- [x] Manual ingest + policy question demo with `--profile ai`
- [x] PR merged; README AI table updated