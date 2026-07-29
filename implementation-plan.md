# Implementation Plan

## Overview

Build a **Support Ticket Management System** as a production-ready monorepo using an incremental, phase-based approach (Phases 0–10). Each phase delivers a working, testable increment merged via a feature branch and pull request before the next phase begins.

**Goals**

- Ship a full-stack app: React SPA + FastAPI API + PostgreSQL + Docker Compose
- Enforce domain rules server-side (RBAC, ticket state machine, validation)
- Maintain quality gates: lint, integration tests, coverage, CI
- Document requirements, acceptance criteria, and setup for assessors

**Approach**

| Layer | Strategy |
|-------|----------|
| **Backend** | Clean architecture — routers → services → repositories → models |
| **Frontend** | TanStack Query for server state; AuthContext for session; shadcn/ui components |
| **Infra** | Docker Compose for local dev; multi-stage images for production |
| **Process** | One branch per phase (`cursor/phase-N-<summary>`); sync with `main` before push |
| **AI** | Cursor Agent for scaffolding, implementation, tests, and PR docs — with project rules and human review |

**Timeline:** 18 July 2026 → 29 July 2026 (assessment window)

---

## Task Breakdown

### Pre-Phase 0 — Repository foundation

| Task | Deliverable |
|------|-------------|
| Monorepo scaffold | `apps/frontend`, `apps/backend`, `docker/`, `migrations/` |
| Environment template | `.env.example`, documented variables |
| Lint & hooks | `scripts/lint.sh`, Ruff + ESLint, `.githooks/`, Cursor hooks |
| Dev orchestration | `harness.example`, `harness.config.example` |
| Cursor config | Rules (architecture, security, PR template), skills (phase-completion, PR description) |
| Docs skeleton | `README.md`, migrations README |

### Phase 0 — Scaffold & health (`cursor/phase-0-scaffold`)

| Task | Deliverable |
|------|-------------|
| Docker Compose stack | Postgres + backend + frontend with hot reload |
| FastAPI skeleton | `/api/v1/health`, `/api/v1/health/ready` |
| React scaffold | Vite + TS + Tailwind; displays backend health |
| Baseline tests | pytest + Vitest smoke tests |

### Phase 1 — Database (`cursor/phase-1-database`)

| Task | Deliverable |
|------|-------------|
| SQLAlchemy models | `users`, `tickets`, `comments`, `sessions` + PostgreSQL enums |
| Alembic | Initial migration; auto-upgrade on startup |
| Repository layer | Base patterns for CRUD queries |
| Integration tests | Tables and enums exist |

### Phase 2 — Authentication (`cursor/phase-2-auth`)

| Task | Deliverable |
|------|-------------|
| Auth API | register, login, logout, refresh, me |
| JWT + sessions | Access/refresh tokens; hashed passwords |
| Seed users | admin, agent, user from env |
| Frontend auth | Login/register pages, protected routes, AuthContext |

### Phase 3 — Ticket CRUD (`cursor/phase-3-ticket-crud`)

| Task | Deliverable |
|------|-------------|
| Ticket API | Create, get, patch title/description/priority/status/assign |
| RBAC in services | Visibility and edit rules by role |
| Frontend | Create ticket, ticket detail, initial Kanban board |
| Integration tests | CRUD and permission cases |

### Phase 4 — Listing & search (`cursor/phase-4-listing-search-filters`)

| Task | Deliverable |
|------|-------------|
| List API | Pagination, `search`, `status`, `priority` filters |
| Frontend | Dashboard list view, filter bar, debounced header search |
| Tests | Filter and pagination integration tests |

### Phase 5 — Comments (`cursor/phase-5-comments`)

| Task | Deliverable |
|------|-------------|
| Comments API | `GET/POST /tickets/{id}/comments` |
| Frontend | Comment thread on ticket detail |
| Tests | Visibility and validation tests |

### Phase 6 — State machine (`cursor/phase-6-state-machine`)

| Task | Deliverable |
|------|-------------|
| Transition rules | `ticket_state_machine.py`; dedicated status endpoint |
| Terminal lock | No edits on `closed` / `cancelled` |
| Tests | Parametrized valid/invalid transitions; edit-lock tests |

### Phase 7 — Dashboard & UX (`cursor/phase-7-dashboard-dark-mode`)

| Task | Deliverable |
|------|-------------|
| Stats API | `GET /tickets/stats` |
| Kanban polish | Drag-and-drop status changes (admin/agent) |
| Dark mode | Theme toggle with localStorage persistence |
| Responsive UI | Mobile nav drawer, layout refinements |

### Phase 8 — CSV export (`cursor/phase-8-csv-export`)

| Task | Deliverable |
|------|-------------|
| Export API | `GET /tickets/export` — self-created tickets only |
| Team API | `GET /users/team` for assignee picker |
| Frontend | Export button, download helper, tooltips |
| Tests | Export content and auth tests |

### Phase 9 — Error handling (`cursor/phase-9-error-handling`)

| Task | Deliverable |
|------|-------------|
| API errors | Consistent envelope, `X-Request-ID`, global exception handlers |
| Frontend UX | `ErrorAlert`, toasts, `getErrorMessage()`, `ErrorBoundary` |
| Tests | 404/422/500 envelope tests; frontend client tests |

### Phase 10 — Production readiness (`cursor/phase-10-production`)

| Task | Deliverable |
|------|-------------|
| CI pipeline | GitHub Actions: lint, backend pytest+coverage, frontend test/build, Docker build |
| Docker hardening | Multi-stage Dockerfiles; non-root production backend |
| Users admin stub | `GET /users`, `GET /users/{id}`; POST/PATCH/DELETE → `501` |
| Test tooling | `scripts/test-backend.sh`, coverage `fail_under = 70` |
| README | Phases 9–10 complete, CI section, API examples |

### Post-implementation — Assessment documentation

| Task | Deliverable |
|------|-------------|
| Candidate info | `candidate-info.md` |
| Requirements | `requirements-analysis.md` |
| Acceptance criteria | `acceptance-criteria.md` |
| Implementation plan | `implementation-plan.md` (this file) |

---

## Milestones

| # | Milestone | Target | Exit criteria |
|---|-----------|--------|---------------|
| M0 | Repo ready | 18 Jul 2026 | Scaffold, lint, Docker, Cursor rules in place |
| M1 | Stack boots | 18–19 Jul | `docker compose up --build`; health checks pass |
| M2 | Data layer live | 19–20 Jul | Models, migrations, integration tests green |
| M3 | Auth complete | 20–21 Jul | Login/register/JWT; protected frontend routes |
| M4 | Core tickets | 21–23 Jul | CRUD, RBAC, Kanban; listing and filters |
| M5 | Collaboration | 23–24 Jul | Comments + state machine fully tested |
| M6 | Polished UI | 24–26 Jul | Dashboard stats, dark mode, responsive layout |
| M7 | Export & team | 26–27 Jul | CSV export, team sidebar, tooltips |
| M8 | Error polish | 27–28 Jul | Request IDs, error envelopes, frontend error UX |
| M9 | Production | 28–29 Jul | CI, Docker hardening, users stub, README complete |
| M10 | Submission | 29 Jul 2026 | Assessment docs committed; PRs merged to `main` |

Each milestone maps to one or more phase branches merged via PR after local lint + test verification.

---

## AI Usage Plan

**Tool:** Cursor Agent (primary)

### How AI was used

| Activity | AI role | Human role |
|----------|---------|------------|
| **Exploration** | Trace codebase, find patterns, read dependencies | Confirm scope and architecture fit |
| **Scaffolding** | Generate routers, services, repos, schemas, React pages | Review layer boundaries and naming |
| **Implementation** | Write feature code following `.cursor/rules/` | Validate business rules and edge cases |
| **Tests** | Integration/unit tests mirroring existing patterns | Ensure meaningful assertions, not trivial coverage |
| **Refactoring** | Small, focused diffs via `refactoring` skill | Reject drive-by changes |
| **Lint & CI** | Run Ruff/ESLint; fix style issues | Approve hook and CI config |
| **Git workflow** | Conventional commits, PR descriptions (`pr-description` skill) | Review diff before push |
| **Documentation** | README updates, assessment markdown files | Fact-check against actual behavior |

### Cursor project configuration

| Asset | Purpose |
|-------|---------|
| **Rules** (`.cursor/rules/`) | Architecture, security, explore-before-change, git-sync-with-main, PR template |
| **Skills** (`.cursor/skills/`) | phase-completion, code-generation, code-review, ruff-lint, eslint-check, git-commit-messages, pr-description |
| **Hooks** (`.cursor/hooks.json`) | Lint gate before git commit/push |

### AI usage principles

1. **Explore before change** — read existing code before editing
2. **One phase per branch** — avoid mixing unrelated work
3. **Test before push** — agent runs lint and test suites; human verifies manually for UI
4. **No secrets** — never commit `.env` or tokens; AI instructed via security rules
5. **Minimal diff** — smallest change that satisfies the phase DoD
6. **Human review** — all AI output reviewed before merge; state machine and RBAC verified against requirements

---

## Risks

| ID | Risk | Impact | Likelihood |
|----|------|--------|------------|
| R1 | **Scope creep** — building ahead of current phase | Delayed delivery, unstable main | Medium |
| R2 | **AI-generated incorrect RBAC** — wrong visibility or permissions | Security / data leak | Medium |
| R3 | **State machine bugs** — invalid transitions allowed client-side only | Data integrity issues | Medium |
| R4 | **Test DB pollution** — integration tests against dev Postgres | Dirty local data, flaky tests | High |
| R5 | **Docker port conflicts** — default 8000/5173 in use | Blocked local dev | Medium |
| R6 | **GitHub PAT scope** — missing `workflow` scope blocks CI file push | Incomplete CI delivery | Medium |
| R7 | **Over-reliance on AI** — merged code without understanding | Hard-to-maintain codebase | Low–Medium |
| R8 | **Frontend/backend contract drift** — camelCase vs snake_case mismatches | Runtime API errors | Medium |
| R9 | **Merge conflicts** — long-lived branch behind `main` | Rework, broken builds | Medium |
| R10 | **Coverage vanity** — tests that pass without asserting behavior | False confidence | Low |

---

## Mitigation

| Risk | Mitigation |
|------|------------|
| **R1 Scope creep** | Strict phase branches; phase-completion skill checklist; DoD per phase in README |
| **R2 RBAC errors** | Enforce authorization in service layer; integration tests per role; 404 instead of 403 for hidden tickets |
| **R3 State machine** | Single `ticket_state_machine.py` source of truth; parametrized integration tests for all valid/invalid transitions |
| **R4 Test DB pollution** | Use CI Postgres service; document `./scripts/test-backend.sh`; advise separate test DB or cleanup after runs |
| **R5 Port conflicts** | Configurable `BACKEND_PORT` / `FRONTEND_PORT` in `.env`; README troubleshooting table |
| **R6 PAT workflow scope** | Document in PR/README; push CI workflow after token scope update |
| **R7 AI over-reliance** | Explore-before-change rule; human smoke tests per phase; code review skill before merge |
| **R8 API contract drift** | Pydantic `serialization_alias`; shared TypeScript types where possible; client integration tests |
| **R9 Merge conflicts** | `git-sync-with-main` rule — fetch and merge `origin/main` before every push |
| **R10 Weak tests** | Parametrized state-machine tests; auth/forbidden cases; coverage gate at 70% with meaningful integration suite |

### Phase completion checklist (every milestone)

```bash
git fetch origin && git merge origin/main   # sync
./scripts/lint.sh                           # lint
./scripts/test-backend.sh -v                # backend tests
cd apps/frontend && npm test -- --run       # frontend tests
docker compose up --build                   # smoke / manual UI check
git push -u origin HEAD                     # only when green
```

---

## Summary

The plan delivers the Support Ticket Management System in **11 incremental phases** (0–10) over **~11 days**, with Cursor Agent accelerating scaffolding and tests while project rules, skills, and human review maintain quality. Production readiness (CI, Docker hardening, documentation) is explicitly scheduled in Phase 10 and the submission milestone rather than deferred indefinitely.
