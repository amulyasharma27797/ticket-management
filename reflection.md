# Reflection

**Candidate:** Amulya Sharma  
**Project:** Support Ticket Management System (TicketFlow)  
**Period:** 18 July 2026 – 29 July 2026  
**Primary AI tool:** Cursor Agent

---

## What I Built

I delivered a full-stack **support ticket management system** as a monorepo across **11 incremental phases** (Pre-Phase 0 scaffold through Phase 10 production readiness). The application is runnable with `docker compose up --build` and covers the complete assessment scope:

| Area | Delivered |
|------|-----------|
| **Auth** | Register, login, logout, refresh, JWT + hashed refresh sessions |
| **Tickets** | CRUD, list/search/filter/pagination, assignment, stats |
| **Workflow** | Server-enforced state machine (`open` → `in_progress` → `resolved` → `closed`, with `cancelled`) |
| **Collaboration** | Comments on tickets |
| **Export** | CSV of self-created tickets with formula-injection protection |
| **Admin** | User list/get; team API for assignment UI; CRUD stubs (`501`) |
| **UI** | Dashboard, Kanban drag-and-drop, dark mode, mobile nav, error toasts |
| **Ops** | Multi-stage Docker, Alembic migrations, GitHub Actions CI (local), lint hooks |
| **Docs** | Requirements, design, API contract, test strategy, acceptance criteria, debugging notes |

**Stack:** FastAPI + SQLAlchemy + PostgreSQL (backend), React + Vite + TypeScript + Tailwind (frontend), Docker Compose (infra).

**Outcome:** 10 feature PRs merged to `main` (#1–#10), Phase 10 PR #11 open, ~122 backend tests, ~52 frontend tests, ≥70% coverage gate configured.

---

## How I Used AI (across the lifecycle)

Cursor Agent was embedded in every phase — not only for code generation but for **process, documentation, and quality gates**.

```mermaid
flowchart LR
  subgraph plan [Plan]
    Blueprint[Blueprint & phases]
    Rules[.cursor/rules]
    Skills[.cursor/skills]
  end

  subgraph build [Build]
    Scaffold[Scaffold & implement]
    Tests[Tests & lint]
  end

  subgraph ship [Ship]
    Review[Code review skill]
    PR[PR description skill]
    Push[git-push.sh]
  end

  subgraph docs [Document]
    Specs[Requirements & API contract]
    Reflect[Reflection & notes]
  end

  plan --> build --> ship --> docs
  docs --> plan
```

| Lifecycle stage | How I used Cursor Agent |
|-----------------|-------------------------|
| **Planning** | Generated implementation blueprint (phases 0–10), broke work into branches and DoD per phase |
| **Setup** | Scaffolded monorepo, Docker, lint hooks, `.cursor/rules` and `.cursor/skills` |
| **Implementation** | Feature code per phase — backend services, routers, React pages, migrations |
| **Testing** | pytest integration suites, parametrized state-machine tests, Vitest client/utils tests |
| **Review** | **code-review** skill before merge; explored codebase before edits (**explore-before-change** rule) |
| **Git / PR** | **git-commit-messages** and **pr-description** skills; `./scripts/git-push.sh` with token from `.env` |
| **Debugging** | Traced failures (test monkeypatch, port mismatch, CSS clipping, PAT scope) with agent assistance |
| **Documentation** | Assessment artifacts: `requirements-analysis.md`, `design-notes.md`, `api-contract.md`, etc. |
| **Submission** | `candidate-info.md`, `reflection.md`, consolidated review and debugging notes |

**Key principle:** AI proposed; I **scoped, reviewed, and validated** before merge. One phase per branch, sync with `main` before push.

---

## What AI Helped With Most

1. **Scaffolding speed** — Phase 0–2 (Docker, health checks, models, auth) would have taken much longer manually. Agent generated folder structure, boilerplate, and wiring consistent with Clean Architecture.

2. **Exhaustive test matrices** — Parametrized state-machine tests (all valid/invalid transitions) were generated quickly and caught real bugs in early status-update logic.

3. **Consistent patterns** — Once routers → services → repositories was established, AI replicated the pattern for tickets, comments, and users with minimal drift.

4. **PR and commit hygiene** — Conventional commits and five-section PR bodies (What, Why, Alternatives, Test cases, Acceptance criteria) stayed consistent via skills.

5. **Documentation at scale** — API contract (22 endpoints), design notes, and test strategy were drafted from the actual codebase, not from memory.

6. **Debugging acceleration** — Agent traced env var chains (`VITE_API_URL` ↔ `BACKEND_PORT` ↔ `CORS_ORIGINS`), identified CSS overflow clipping, and suggested the temporary-route pattern for the 500 error test.

7. **Lint and hook setup** — Ruff, ESLint, pre-commit/pre-push hooks, and Cursor `lint-before-git.sh` were configured once and reused every phase.

---

## What AI Got Wrong

| Issue | What happened | How I caught it |
|-------|---------------|-----------------|
| **Unreliable test monkeypatch** | Agent patched `health.health` to test 500 handler; test still returned 200 | Ran pytest in isolation; switched to temporary `_test-boom` route |
| **Git push ref format** | Initial `git-push.sh` used `-u origin branch` with token URL remote | Push failed; fixed to `BRANCH:BRANCH` |
| **Drive-by refactors** | Agent sometimes suggested unrelated cleanup across files | Rejected per minimal-diff rule; kept changes phase-scoped |
| **Blueprint vs reality gaps** | Docs assumed MSW, React Testing Library, separate test DB | Not installed/implemented; updated `test-strategy.md` to reflect actual suite |
| **Assumed TanStack Query everywhere** | Standards say Query for server state; dashboard still uses `useEffect` fetch | Accepted for assessment; noted as follow-up |
| **CI workflow push** | Agent committed `ci.yml` without warning about PAT `workflow` scope | GitHub rejected push; stashed file and documented fix |
| **Test data pollution** | Running pytest against dev Postgres left hundreds of fake users/tickets | Noticed in UI; traced to `register_user()` in conftest; manual DB cleanup |
| **UI clipping fixes (first attempt)** | Sometimes added classes without checking parent `overflow` chain | Verified in browser; portal fix needed for Select dropdown |

**Pattern:** AI is strong at generating code that *looks* correct; **tests and manual smoke** exposed gaps the model did not predict.

---

## How I Validated AI Output

I did not trust generated code until it passed a repeatable checklist:

### Automated gates

```bash
./scripts/lint.sh
DATABASE_URL=postgresql+psycopg2://ticket_user:<pw>@localhost:5432/ticket_db ./scripts/test-backend.sh -v
cd apps/frontend && npm test -- --run
docker compose up --build   # smoke
```

### Manual verification

- Swagger (`/api/v1/docs`) for new endpoints
- Browser flows: login → create ticket → comment → Kanban drag (admin) → export CSV
- Role checks: regular user cannot change status; hidden ticket returns 404

### Code review discipline

- Read full diff, not just agent summary
- Trace RBAC and state machine in **service layer**, not only UI
- Confirm no secrets in diff (`.env` never committed)
- **phase-completion** skill checklist before every push

### Documentation cross-check

- `api-contract.md` verified against routers and Pydantic schemas
- `acceptance-criteria.md` items checked against real behavior
- Assessment docs updated when implementation differed from blueprint

---

## What I Would Improve Next

| Priority | Improvement | Why |
|----------|-------------|-----|
| **1** | Dedicated test database (`ticket_db_test`) | Prevent dev DB pollution from integration tests |
| **2** | Playwright smoke suite | Login → ticket → comment → export in CI |
| **3** | `@testing-library/react` for key components | `ProtectedRoute`, forms, Kanban permissions |
| **4** | TanStack Query on dashboard | Cache, invalidation, loading/error consistency |
| **5** | Full users admin CRUD | Replace `501` stubs with real service + tests |
| **6** | httpOnly cookies or BFF for tokens | Reduce XSS exposure vs `localStorage` JWT |
| **7** | Push CI workflow after PAT `workflow` scope | Complete Phase 10 CI on GitHub |
| **8** | Rate limiting on auth endpoints | Brute-force protection for production |
| **9** | Audit log for status/assignment changes | Compliance and support debugging |
| **10** | Optimistic locking on ticket updates | Safer concurrent Kanban edits |

If I restarted the project, I would invest in **test DB isolation** and **E2E smoke** in Phase 1–2 rather than retrofitting after pollution occurred.

---

## Reusable Workflow (prompts, rules, specs, templates)

These artifacts made AI output predictable across 10 phases. I would reuse them on any similar greenfield project.

### Cursor rules (`.cursor/rules/`)

| Rule | Purpose |
|------|---------|
| `project-overview.mdc` | Stack, architecture, phase approach — always on |
| `explore-before-change.mdc` | Read codebase before editing |
| `backend-standards.mdc` | Routers → services → repos; API envelope |
| `frontend-standards.mdc` | API layer, shadcn, auth, errors |
| `testing-standards.mdc` | When tests required; parametrized state machine |
| `security-and-secrets.mdc` | No secrets; 404 for hidden resources |
| `git-sync-with-main.mdc` | Merge `origin/main` before push |
| `pull-request-template.mdc` | Required PR sections |
| `linting-standards.mdc` | Ruff + ESLint workflow |

### Cursor skills (`.cursor/skills/`)

| Skill | When to invoke |
|-------|----------------|
| `phase-completion` | End of every phase — DoD checklist |
| `code-generation` | New features following architecture |
| `code-review` | Before PR — severity-ranked findings |
| `git-commit-messages` | After lint, before commit |
| `pr-description` | Opening/updating PRs |
| `ruff-lint` / `eslint-check` | Before commit on Python/TS changes |
| `refactoring` | Behavior-preserving cleanup only |

### Hooks

- `.cursor/hooks.json` + `lint-before-git.sh` — block commit/push if lint fails

### Scripts

| Script | Use |
|--------|-----|
| `./scripts/lint.sh` | Ruff + ESLint |
| `./scripts/test-backend.sh` | pytest + Alembic against Postgres |
| `./scripts/git-push.sh` | Push with `GITHUB_TOKEN` from `.env` |
| `./scripts/setup-githooks.sh` | Install pre-commit/pre-push |

### Specs and templates (assessment / project docs)

| Document | Role |
|----------|------|
| `requirements-analysis.md` | FR/NFR, assumptions, edge cases |
| `design-notes.md` | Architecture, validation, error strategy |
| `api-contract.md` | Endpoint contract for humans and reviewers |
| `implementation-plan.md` | Phases, milestones, risks |
| `test-strategy.md` | What is / isn't tested |
| `acceptance-criteria.md` | Merge checklist |
| `debugging-notes.md` | Incident log |
| `code-review-notes.md` | Review findings and rejected suggestions |

### Example prompts that worked well

**Phase kickoff**

> Implement Phase N per blueprint. Branch `cursor/phase-N-summary`. Explore existing code first. Match patterns from Phase N-1. Add integration tests for auth, validation, and forbidden paths. Do not skip ahead.

**Pre-push**

> Run phase-completion checklist. Lint, backend tests, frontend tests. Sync with main. Draft conventional commit and PR description with alternatives and acceptance criteria.

**Debugging**

> This test fails: [error]. Trace the call path. Propose minimal fix. Do not refactor unrelated files.

**Documentation**

> Generate api-contract.md from actual routers and schemas in apps/backend. Include validation rules and error codes.

### Workflow summary

1. **Plan** — phase scope + DoD  
2. **Explore** — read rules, existing code, tests  
3. **Implement** — agent generates; human scopes diff  
4. **Verify** — lint + pytest + vitest + smoke  
5. **Review** — code-review skill + self-review  
6. **Ship** — commit, push, PR with template  
7. **Document** — update README and assessment docs  

---

## Closing thought

AI acted as a **force multiplier** for scaffolding, tests, and documentation — but **domain correctness** (state machine, RBAC, error contracts) required deliberate validation. The highest ROI was not faster typing; it was **enforcing repeatable process** through rules, skills, and phase gates so each merge left the system in a working, testable state.

The reusable asset from this assessment is not only the application code but the **`.cursor/` configuration and document set** that can bootstrap the next project with the same quality bar.
