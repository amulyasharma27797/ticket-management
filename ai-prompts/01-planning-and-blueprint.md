# Planning & Blueprint

---

## P1 — Initial blueprint (no code)

**Prompt (summary):**
> Create a production-ready monorepo blueprint for a Support Ticket Management System. **Do NOT generate application code yet.** Include tech stack (React/Vite/TS, FastAPI, PostgreSQL, Docker), Clean Architecture layers, JWT auth, ticket state machine, phased delivery 0–10, API design, testing strategy, and folder structure under `apps/frontend`, `apps/backend`.

**AI response:**
- Produced full implementation blueprint: architecture diagram, API envelope, RBAC, state machine transitions, phase roadmap, test approach, Docker layout.

**Accepted:**
- Phased delivery (0–10), Clean Architecture, consistent JSON envelope, server-side state machine.
- Monorepo layout `apps/frontend`, `apps/backend`, `docker/`.

**Changed:**
- Later split blueprint tracking between Cursor plan file and README (removed separate `docs/` tree per P7).

**Rejected:**
- Immediate code generation — explicitly deferred until Phase 0.

**Why:** Strong context-setting prompt; established constraints before any implementation.

---

## P2 — Migrations folder

**Prompt:**
> cool, just add migrations folder to have a track for them too

**AI response:**
- Moved Alembic to repo-root `migrations/versions/`, `alembic.ini` at root, updated blueprint paths.

**Accepted:**
- Top-level `migrations/` with version-controlled history.

**Changed:**
- None.

**Rejected:**
- Keeping migrations only inside `apps/backend/` — wanted visible schema history at monorepo root.

**Why:** Iteration on blueprint; small, precise correction.

---

## P3 — Virtualenv strategy

**Prompt:**
> how we will handle the virtualenv, via poetry or pip virtualenv

**AI response:**
- Compared Poetry vs pip+venv; recommended **pip + venv + requirements.txt** for Docker parity and simplicity.

**Accepted:**
- `requirements.txt` / `requirements-dev.txt`, Python 3.12 venv for local dev.

**Changed:**
- Documented in blueprint Section 17 and README.

**Rejected:**
- Poetry/pipenv — extra tooling not needed for assessment scope.

**Why:** Architecture decision with trade-offs stated; I chose simpler path aligned with Docker.

---

## P4 — Test cases in blueprint

**Prompt:**
> cool, and what about test cases?

**AI response:**
- Expanded Section 15: pytest integration against Postgres, parametrized state machine, Vitest + RTL + MSW, per-phase test map, `conftest.py` fixtures.

**Accepted:**
- Tests ship with each phase; parametrized state machine mandatory.

**Changed:**
- **Reality gap:** MSW/RTL and separate `ticket_test_db` planned but not fully implemented — documented honestly in `test-strategy.md`.

**Rejected:**
- Waiting until Phase 10 for all tests.

**Why:** Shows planning for quality; later honest about what was deferred.
