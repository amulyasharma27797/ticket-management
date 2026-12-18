# AI Phase 0 — Scaffold and documentation

## What it does

Sets up C2 delivery: roadmap and rules in the README/Cursor config, ticket phase docs, synthetic RAG pack under `data/`, backend `app/ai/` module with `GET /api/v1/assistant/health`, LLM/Chroma env templates, and optional Chroma service in Docker Compose (`--profile ai`).

## Why it is required

The ticket app is complete; the assessment adds an assistant on top. Shared docs, data layout, and a thin API stub prove the monorepo can host assistant work before LLM/RAG/MCP code lands.

**Data rules:** RAG ← `data/support_assistant_rag_knowledge_base/` only · MCP ← live tickets via existing RBAC · Memory ← separate store (later phase).

## Steps we took

1. Documented C2 AI phases and git workflow — PRs [#13](https://github.com/amulyasharma27797/ticket-management/pull/13), [#14](https://github.com/amulyasharma27797/ticket-management/pull/14).
2. Vendored knowledge pack — PR [#15](https://github.com/amulyasharma27797/ticket-management/pull/15).
3. Added `apps/backend/app/ai/` (`knowledge_base`, `router`), settings in `core/config.py`, mounted `./data` in Compose, optional `chroma` service with profile `ai`.
4. Documented env vars in `.env.example` and README; integration test for assistant health.

## Working example (layman flow)

```mermaid
flowchart LR
  Ops[Operator or developer]
  Health[Assistant health endpoint]
  KB[Knowledge pack on disk]
  Ops -->|"GET /api/v1/assistant/health"| Health
  Health -->|"counts policy documents"| KB
  Health --> Ops
```

Someone hits the assistant health URL and sees that the synthetic help articles are present and how many exist, before any chat or RAG pipeline is wired.

## Metadata

| Field | Value |
|-------|--------|
| **Branch** | `cursor/aiphase-0-ai-scaffold` (and earlier `aiphase-0-*` doc/KB branches) |
| **PR** | #13, #14, #15, plus scaffold PR when merged |
| **Status** | Complete (pending final scaffold PR merge) |
| **C2 scenarios** | Setup and data rules (foundation for all 12 scenarios) |
| **Key paths** | `apps/backend/app/ai/`, `data/support_assistant_rag_knowledge_base/`, `docker-compose.yml` |
| **Tests** | `test_assistant_health.py`, `docker compose up` |

### Definition of done

- [x] README AI phase table and links
- [x] `docs/phases/` backfill 0–10
- [x] `docs/ai-phases/` template and index
- [x] Knowledge pack vendored into `data/`
- [x] Assistant module skeleton and env documentation
- [x] This file updated before AI Phase 0 merge