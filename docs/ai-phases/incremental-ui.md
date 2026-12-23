# Incremental assistant UI

We ship **assistant UI in the same PRs as backend AI phases** instead of waiting for a single “Phase 6 only” drop.

| AI phase | UI addition (cumulative) |
|----------|---------------------------|
| **1** | `/assistant` full page + **popup** (violet FAB on dashboard team rail above **+**; floating FAB on smaller/other pages) — **one thread per browser tab**: same React context + `sessionStorage`, so left-nav full page and right-rail popup stay in sync until you **Clear** or close the tab; assistant replies render **Markdown** (bold, lists, paragraphs) |
| **2** | Citations / sources from RAG chunks; **admin-only** “Sync knowledge base” / “Sync KB” (calls `POST /assistant/ingest`) on `/assistant` and popup header |
| **3** | **Tool status** lines when MCP ticket lookup runs; admin **Chaser flows** explorer (`/assistant/flows`) |
| **4** | Chat history loaded from server; clear chat starts a new `conversationId` |
| **4** | Conversation persists across reloads (`conversationId` + server hydrate) |
| **5** | Confirmation cards before writes (create, status, description, assign) |
| **6** | Starter prompts, mobile popup sheet, memory copy on `/assistant` |
| **7** | C2 scenario labels on starter chips (SLA, login ticket, refund follow-up) |

**AI Phase 6** in the roadmap remains the **UX hardening** milestone, not the first time users see a chat screen.
