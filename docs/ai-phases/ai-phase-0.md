# AI Phase 0 — Scaffold and documentation

## What it does

Sets up how C2 work is delivered: AI phase roadmap in the README, git/phase-completion rules for `cursor/aiphase-*` branches, backfilled ticket phase docs under `docs/phases/`, the synthetic RAG knowledge pack under `data/support_assistant_rag_knowledge_base/`, and (remaining) backend `ai/` module skeleton.

## Why it is required

The ticket app is complete; the assessment adds an assistant on top. Without shared docs, branch rules, and KB data layout, later AI phases (LLM, RAG, MCP) would be inconsistent and hard to review.

**Data rules:** RAG ← `data/support_assistant_rag_knowledge_base/` only · MCP ← live tickets via existing RBAC · Memory ← separate store (later phase).

## Steps we took

1. Synced `main`; branched `cursor/aiphase-0-scaffold`.
2. Documented C2 AI phases in README; updated Cursor git-sync, project-overview, and phase-completion skill — PR [#13](https://github.com/amulyasharma27797/ticket-management/pull/13).
3. Added `docs/phases/` index, template, and backfill `phase-0.md` … `phase-10.md`; added `docs/ai-phases/` index and template.
4. Vendored synthetic knowledge pack from [practice-project-using-ai](https://github.com/Grijesh-Chauhan/practice-project-using-ai) into `data/support_assistant_rag_knowledge_base/` (see [data/README.md](../../data/README.md)).
5. *(Pending)* Add `.env.example` LLM vars; `apps/backend/app/ai/` skeleton; optional vector DB hook in Compose.

## Working example (layman flow)

```mermaid
flowchart LR
  Team[Project team]
  Docs[Phase docs and rules]
  Repo[Repository]
  Next[Next AI phase branches]
  Team --> Docs --> Repo
  Repo --> Next
```

Contributors open the README and phase docs to see what shipped in each ticket phase and how to branch for the next assistant milestone.

## Metadata

| Field | Value |
|-------|--------|
| **Branch** | `cursor/aiphase-0-scaffold` |
| **PR** | [#13](https://github.com/amulyasharma27797/ticket-management/pull/13) (workflow docs); further PRs for KB + code scaffold |
| **Status** | In progress |
| **C2 scenarios** | Setup and data rules (foundation for all 12 scenarios) |
| **Key paths** | `docs/phases/`, `docs/ai-phases/`, `data/support_assistant_rag_knowledge_base/`, `apps/backend/app/ai/` (planned) |
| **Tests** | Docs-only increments: no app tests; remainder: `docker compose up`, KB folder present |

### Definition of done (full AI Phase 0)

- [x] README AI phase table and links
- [x] `docs/phases/` backfill 0–10
- [x] `docs/ai-phases/` template and index
- [x] Knowledge pack vendored into `data/`
- [ ] Assistant module skeleton and env documentation
- [ ] This file updated before final AI Phase 0 merge