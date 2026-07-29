# PR Description

**Title:** `feat: Support Ticket Management System — full assessment delivery (Phases 0–10)`

**Author:** Amulya Sharma  
**Base branch:** `main`  
**Delivery window:** 18 July 2026 – 29 July 2026  
**Related PRs:** #1 (Phase 0) → #11 (Phase 10) merged

---

## Summary

This delivery implements **TicketFlow** — a production-ready support ticket management monorepo built incrementally across **10 phases**. The system provides JWT authentication with role-based access control, full ticket lifecycle management with a server-enforced state machine, comments, search/filter/pagination, CSV export, and a responsive React dashboard with dark mode and Kanban drag-and-drop.

The backend follows **Clean Architecture** (`routers → services → repositories → models`); the frontend is a React SPA with a centralized API client, consistent error handling, and utility-tested transition/permission helpers. Infrastructure includes Docker Compose, multi-stage production Dockerfiles, Alembic migrations, GitHub Actions CI, and local dev tooling (`harness`, `test-backend.sh`, lint hooks).

---

## Features Implemented

### Authentication & users

- Register, login, logout, refresh tokens, `/auth/me`
- JWT access tokens + hashed refresh sessions in PostgreSQL
- Seeded users: `admin@example.com`, `agent@example.com`, `user@example.com`
- Roles: `admin`, `agent`, `user`
- Admin: list all users (`GET /users`)
- Admin/agent: get user by ID (`GET /users/{id}`)
- Team members API for assignment UI (`GET /users/team`)
- User create/update/delete stubs → `501 NOT_IMPLEMENTED`

### Tickets & workflow

- Create, read, update tickets (title, description, priority)
- Server-enforced status state machine with terminal `closed` / `cancelled`
- Status changes and assignment (admin/agent only)
- Role-based visibility (users see own/assigned; agents/admins see all)
- Paginated list with `search`, `status`, `priority` filters
- Dashboard stats (`GET /tickets/stats`)
- CSV export of self-created tickets

### Comments

- Add and list comments on visible tickets

### Frontend / UX

- Login, register, protected routes
- Dashboard with list + Kanban views
- Kanban drag-and-drop status changes (admin/agent)
- Debounced header search and filter bar
- Ticket create and detail pages with validation
- Dark mode with persisted preference
- Mobile navigation drawer
- Error alerts, toasts, `ErrorBoundary`
- Team sidebar with tooltips

### Operations

- Health and readiness endpoints
- `docker compose up --build` with hot reload
- Multi-stage Docker images (dev + hardened production)
- GitHub Actions CI workflow (lint, test, build)
- Pre-commit / pre-push lint hooks

---

## Technical Changes

### Repository structure

```
ticket-management/
├── apps/frontend/          # React + Vite + TypeScript SPA
├── apps/backend/           # FastAPI Clean Architecture API
├── migrations/versions/    # Alembic schema (20260718_0001)
├── docker/                 # Multi-stage Dockerfiles, nginx.conf
├── scripts/                # lint.sh, test-backend.sh, git-push.sh
├── .cursor/                # Rules, skills, hooks
└── *.md                    # Assessment & project documentation
```

### Backend highlights


| Area              | Implementation                                                        |
| ----------------- | --------------------------------------------------------------------- |
| **API**           | REST at `/api/v1`; JSON envelope `{ success, data, meta? }`           |
| **Auth**          | bcrypt passwords; JWT; session table with hashed refresh tokens       |
| **Domain**        | `TicketService`, `CommentService`, `AuthService`, `UserService`       |
| **State machine** | `ticket_state_machine.py` — single source of truth                    |
| **Errors**        | `AppException` hierarchy; global 404/422/500 handlers; `X-Request-ID` |
| **Export**        | `format_tickets_csv()` with formula-injection escaping                |


### Frontend highlights


| Area            | Implementation                                                            |
| --------------- | ------------------------------------------------------------------------- |
| **Routing**     | React Router — `/`, `/login`, `/register`, `/tickets/new`, `/tickets/:id` |
| **API client**  | `api/client.ts` — Bearer auth, refresh retry, `ApiError`                  |
| **Permissions** | `ticketPermissions.ts`, `ticketTransitions.ts` (mirror backend)           |
| **Theme**       | `ThemeProvider` + `localStorage` persistence                              |
| **UI**          | Tailwind, glass panels, custom Select (portaled), Tooltip component       |


### Infrastructure


| Component               | Details                                                                        |
| ----------------------- | ------------------------------------------------------------------------------ |
| **docker-compose.yml**  | Postgres 16, backend, frontend (`development` targets)                         |
| **backend.Dockerfile**  | `development`, `production` (non-root `app`), `test`                           |
| **frontend.Dockerfile** | `development` (Vite), `production` (nginx)                                     |
| **CI**                  | `.github/workflows/ci.yml` — lint, pytest+coverage, Vitest+build, docker build |


### Phase delivery map


| Phase | PR  | Focus                                       |
| ----- | --- | ------------------------------------------- |
| 0     | #1  | Docker scaffold, health checks, React shell |
| 1     | #2  | Models, Alembic migrations                  |
| 2     | #3  | JWT auth, login/register                    |
| 3     | #4  | Ticket CRUD, Kanban                         |
| 4     | #5  | Listing, search, filters                    |
| 5     | #6  | Comments                                    |
| 6     | #7  | State machine test matrix                   |
| 7     | #8  | Dashboard stats, dark mode, UI revamp       |
| 8     | #9  | CSV export, team API, tooltips              |
| 9     | #10 | Error envelopes, request IDs, error UX      |
| 10    | #11 | CI, Docker hardening, users admin stub      |


---

## Database Changes

**Migration:** `20260718_0001_initial_schema.py` (single initial revision)

### Tables


| Table      | Purpose                                                 |
| ---------- | ------------------------------------------------------- |
| `users`    | Accounts with `user_role` enum                          |
| `tickets`  | Support tickets with priority/status enums, assignee FK |
| `comments` | Ticket comments (`ON DELETE CASCADE`)                   |
| `sessions` | Refresh token hashes for logout/revocation              |


### PostgreSQL enums

- `user_role`: `admin`, `agent`, `user`
- `ticket_priority`: `low`, `medium`, `high`, `critical`
- `ticket_status`: `open`, `in_progress`, `resolved`, `closed`, `cancelled`

### Indexes

- `users.email` (unique)
- `tickets.status`, `tickets.assigned_to_id`, `tickets.created_by_id`
- `comments.ticket_id`
- `sessions.user_id`, `sessions.refresh_token_hash` (unique)

**Note:** No additional migrations after initial schema; all features fit the Phase 1 model.

---

## Testing Done

### Commands run

```bash
./scripts/lint.sh
DATABASE_URL=postgresql+psycopg2://ticket_user:<password>@localhost:5432/ticket_db \
  ./scripts/test-backend.sh -v --cov=app --cov-report=term-missing
cd apps/frontend && npm test -- --run
docker compose up --build   # manual smoke
```

### Backend (`pytest`)


| Suite               | Coverage                                                   |
| ------------------- | ---------------------------------------------------------- |
| Auth                | register, login, refresh, logout, protected routes         |
| Tickets             | CRUD, RBAC, filters, pagination, status, assign            |
| State machine       | Parametrized valid/invalid transitions; terminal edit lock |
| Comments            | add, list, visibility, validation                          |
| Export              | CSV content, self-scope, auth                              |
| Stats               | counts by status/priority, role scoping                    |
| Users admin         | list, get, 501 stubs                                       |
| Errors              | 404/422/401/500 envelopes, `X-Request-ID`                  |
| Health / migrations | liveness, readiness, tables/enums                          |


**Results:** ~122 tests passed; coverage ≥70% (`pyproject.toml` `fail_under = 70`)

### Frontend (`Vitest`)

- API client (token attach, refresh, error parsing)
- Auth error utilities, ticket transitions, list query builder
- Theme, download, team members, sidebar nav, user initials

**Results:** 52 tests passed

### Manual verification

- Login as admin, agent, user — verify role-specific UI
- Create ticket → add comment → change status via Kanban (admin)
- Search and filter dashboard
- Export CSV from dashboard
- Dark mode toggle persists on reload
- Swagger docs at `/api/v1/docs`

---

## AI Usage Summary

**Tool:** Cursor Agent (primary)


| Phase        | AI contribution                                                            |
| ------------ | -------------------------------------------------------------------------- |
| **Planning** | Implementation blueprint, phase breakdown, `.cursor` rules/skills          |
| **Scaffold** | Monorepo layout, Docker, lint hooks, README                                |
| **Features** | Backend services/routers, React pages, migrations per phase                |
| **Tests**    | Integration suites, parametrized state-machine matrix, Vitest modules      |
| **Review**   | `code-review` skill — severity-ranked findings before merge                |
| **Git/PR**   | Conventional commits, PR bodies with alternatives + acceptance criteria    |
| **Docs**     | Assessment artifacts (`requirements-analysis.md`, `api-contract.md`, etc.) |
| **Debug**    | Traced port/env mismatches, test monkeypatch issue, CSS clipping           |


**Human validation:** Lint + full test suites + browser smoke before every push. AI proposed; I scoped, reviewed, and verified domain rules (RBAC, state machine) in the service layer.

See `reflection.md` and `debugging-notes.md` for detailed AI wins and failures.

---

## Screenshots / Demo Notes

### Quick start

```bash
cp .env.example .env          # set passwords, ports, SECRET_KEY
docker compose up --build
```


| Service       | URL (default)                                                          |
| ------------- | ---------------------------------------------------------------------- |
| Frontend      | [http://localhost:5173](http://localhost:5173)                         |
| API / Swagger | [http://localhost:8000/api/v1/docs](http://localhost:8000/api/v1/docs) |


*If ports customized in `.env`, match `VITE_API_URL` and `CORS_ORIGINS`.*

### Demo script (5 minutes)

1. **Login** as `admin@example.com` (password from `SEED_USER_PASSWORD` in `.env`)
2. **Dashboard** — view stat cards, Kanban columns, team sidebar
3. **Create ticket** — `/tickets/new` with title, description, priority
4. **Kanban** — drag ticket from Open → In Progress
5. **Ticket detail** — add comment, change priority
6. **Search** — header search filters tickets
7. **Export** — "Export my tickets" downloads CSV
8. **Dark mode** — toggle in header; reload to confirm persistence
9. **Role check** — logout; login as `user@example.com`; confirm no status drag on Kanban
10. **API** — Swagger: `GET /tickets/stats`, `GET /users` (admin)

### Screenshot placeholders

> Add screenshots for assessment submission:
>
> - Login page (light + dark)
> - Dashboard Kanban view
> - Ticket detail with comments
> - Swagger `/api/v1/docs`
> - GitHub Actions CI run (after workflow push)

---

## Known Limitations


| Limitation                    | Details                                                                       |
| ----------------------------- | ----------------------------------------------------------------------------- |
| **Users admin CRUD**          | `POST/PATCH/DELETE /users` return `501` — list/get only                       |
| **CI workflow on GitHub**     | `.github/workflows/ci.yml` may require PAT `workflow` scope to push           |
| **Test DB isolation**         | Integration tests can pollute dev Postgres if `DATABASE_URL` points at dev DB |
| **No E2E suite**              | Playwright not implemented; manual smoke used                                 |
| **No component render tests** | Vitest covers utils/client; no `@testing-library/react`                       |
| **JWT in localStorage**       | XSS risk vs httpOnly cookies — acceptable for assessment                      |
| **Open self-registration**    | No invite-only or email verification                                          |
| **Kanban concurrency**        | Last-write-wins; no optimistic locking                                        |
| **Export scope**              | Self-created tickets only (not all visible tickets for agents)                |
| **Comments**                  | Append-only; no edit/delete                                                   |
| **Single migration**          | No audit/history tables for status changes                                    |


---

## Future Improvements

1. **Isolated test database** — `ticket_db_test` with rollback or ephemeral CI Postgres only
2. **Playwright smoke** — login → ticket → comment → export in CI
3. **Full users admin CRUD** — replace `501` stubs with service + tests
4. **TanStack Query** on dashboard — cache, invalidation, consistent loading states
5. **React Testing Library** — `ProtectedRoute`, forms, Kanban permissions
6. **httpOnly session cookies** or BFF for token storage
7. **Rate limiting** on `/auth/login` and `/auth/register`
8. **Audit log** — ticket status and assignment history
9. **Notifications** — email or in-app on assignment/status change
10. **File attachments** on tickets/comments
11. **Push CI workflow** — add `workflow` scope to GitHub PAT and merge #11
12. **SLA / due dates** by priority

---

## Related documentation


| Document                                             | Purpose                          |
| ---------------------------------------------------- | -------------------------------- |
| [README.md](README.md)                               | Setup, phases, API examples      |
| [requirements-analysis.md](requirements-analysis.md) | FR/NFR, assumptions              |
| [design-notes.md](design-notes.md)                   | Architecture, validation, errors |
| [api-contract.md](api-contract.md)                   | Full API reference               |
| [test-strategy.md](test-strategy.md)                 | Test scope and gaps              |
| [acceptance-criteria.md](acceptance-criteria.md)     | Merge checklist                  |
| [implementation-plan.md](implementation-plan.md)     | Phases and milestones            |
| [debugging-notes.md](debugging-notes.md)             | Issues and fixes                 |
| [code-review-notes.md](code-review-notes.md)         | Review findings                  |
| [reflection.md](reflection.md)                       | AI lifecycle reflection          |
| [candidate-info.md](candidate-info.md)               | Candidate and setup summary      |


---

## Checklist for reviewer

- `docker compose up --build` starts all services
- Health and readiness endpoints return 200
- Auth flow works (register, login, me, logout)
- Ticket CRUD and state machine enforced server-side
- RBAC: user cannot change status; hidden tickets return 404
- Comments, export, stats, team API functional
- Lint and test suites pass locally
- Assessment documentation complete
- CI green on GitHub (pending workflow file push with PAT scope)
- Screenshots attached (candidate to add)

