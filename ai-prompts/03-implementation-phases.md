# Implementation Phases

---

## P10 — Phase 0 kickoff

**Prompt:**
> lets implement phase 0

**AI response:**
- Docker Compose (Postgres, backend, frontend), health endpoints, React scaffold, baseline pytest/Vitest.

**Accepted:**
- `docker compose up --build` as DoD.
- Hot reload via volume mounts.

**Changed:**
- Port conflict fix when 5173 in use (see P22).

**Rejected:**
- Skipping health integration tests.

**Why:** Clear phase boundary; verified before push (PR #1).

---

## P11 — Phase 1 after sync

**Prompt:**
> lets move to phase 1 after taking the latest pull from main

**AI response:**
- Synced `main`, branch `cursor/phase-1-database`, SQLAlchemy models, Alembic initial migration, integration tests.

**Accepted:**
- Models: users, tickets, comments, sessions + PostgreSQL enums.
- Migrations auto-run on backend startup.

**Changed:**
- None significant.

**Rejected:**
- Starting Phase 1 without pull — enforced sync first.

**Why:** Demonstrates git-sync discipline.

---

## P12 — Phase 2 + git sync rule

**Prompt (summary):**
> take latest pull from main and start with phase 2

**AI response:**
- JWT auth, register/login/logout/refresh, seed users, frontend auth pages.

**Accepted:**
- bcrypt + session table for refresh tokens.
- Protected routes.

**Changed:**
- Field-level validation UX improved after P14 iteration.

**Why:** Standard phase pattern: sync → branch → implement → test → PR.

---

## P13 — Git sync as permanent rule

**Prompt (summary):**
> take latest pull from main — set this as a rule before implementing any new ticket. Also before pushing to any feature branch, sync with main first... now lets start implementing phase 3

**AI response:**
- Created `.cursor/rules/git-sync-with-main.mdc`.
- Implemented ticket CRUD, Kanban foundation, status patches.

**Accepted:**
- Rule always applied for new phases and pre-push.
- Ticket service RBAC patterns.

**Changed:**
- Dashboard UI heavily iterated in Phase 3+ (see `04-ui-ux-iteration.md`).

**Rejected:**
- Large UI polish in same commit as core CRUD — split across iterations.

**Why:** Process rule codified from real need; phase scope kept mergeable.

---

## P14 — Phases 4–6 (representative)

**Prompt:**
> lets commit this rule with next commit and start implementing the next phase 4

**AI response:**
- Server-side list filters (`search`, `status`, `priority`), pagination meta, `TicketFilterBar`, debounced search.

**Accepted:**
- Filters on API, not client-only.
- Integration tests for filters and pagination.

**Phases 5–6 (summarized):**
- **Phase 5:** Comments API + detail thread — accepted nested routes.
- **Phase 6:** Parametrized state machine tests — accepted exhaustive valid/invalid matrix.

**Rejected (Phase 6):**
- Client-only transition validation without server tests.

**Why:** Backend-first for domain rules; tests mandatory per testing standards rule.

---

## P15 — Phase 7–10 kickoffs

| Prompt | AI delivered | Accepted | Rejected |
|--------|--------------|----------|----------|
| implement phase 7 (via dashboard/dark mode work) | Stats API, ThemeProvider, UI revamp | Dark mode persistence, `GET /tickets/stats` | Full page rewrite without tests |
| start implementing phase 8 | CSV export, team API, tooltips | Self-scoped export, formula escape | Export all tickets for agents |
| implement phase 9 | Error envelopes, `X-Request-ID`, toasts | Global handlers, `ErrorAlert` | Exposing stack traces in API |
| implement phase 10 | CI workflow, Docker hardening, users stub | Multi-stage Dockerfiles, `test-backend.sh` | Full user CRUD in same phase |

**Why:** Later phases explicitly included production and documentation deliverables.
