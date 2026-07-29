# Design Notes

## Architecture Overview (frontend, backend, database)

The system is a **monorepo** with a React SPA talking to a FastAPI REST API over HTTPS/HTTP, backed by PostgreSQL. Docker Compose orchestrates all three services for local development and CI parity.

```mermaid
flowchart TB
  subgraph client [Frontend - React SPA]
    Pages[Pages]
    Components[Components]
    Hooks[Hooks / Context]
    API[api/* modules]
    Pages --> Components
    Pages --> Hooks
    Hooks --> API
  end

  subgraph server [Backend - FastAPI]
    Routers[Routers]
    Services[Services]
    Repos[Repositories]
    Models[SQLAlchemy Models]
    Routers --> Services
    Services --> Repos
    Repos --> Models
  end

  subgraph data [Database]
  PG[(PostgreSQL 16)]
  end

  API -->|REST /api/v1 JSON| Routers
  Models --> PG
```

| Layer | Location | Responsibility |
|-------|----------|----------------|
| **Frontend** | `apps/frontend/` | UI, routing, client state, API client |
| **Backend** | `apps/backend/app/` | HTTP API, business rules, persistence |
| **Database** | PostgreSQL + `migrations/` | Relational storage, enums, FK constraints |
| **Infra** | `docker/`, `docker-compose.yml` | Containerized dev and production images |

**Key design decisions**

- **Backend is source of truth** for authorization, validation, and ticket state transitions
- **Thin routers** — parse HTTP, call services, return envelope responses
- **No raw `fetch` in components** — all HTTP goes through `api/client.ts` and domain modules (`api/tickets.ts`, `api/auth.ts`, etc.)
- **TanStack Query** (where used) for server-state caching; **React Context** for auth, theme, and toasts
- **Alembic** for schema versioning; migrations auto-apply on backend startup

---

## Frontend Design

### Stack

React 18, Vite, TypeScript, Tailwind CSS, shadcn/ui, React Router v6, TanStack Query

### Folder structure

```
apps/frontend/src/
├── api/              # HTTP client + domain API modules + shared types
├── components/       # UI, layout, tickets, team
├── context/          # AuthContext, ThemeProvider, ToastContext
├── hooks/            # useAuth, useTheme, useLayoutSearch, useToast
├── pages/            # Route-level views
├── routes/           # AppRoutes, ProtectedLayout wiring
└── utils/            # Permissions, transitions, theme, download, errors
```

### Routing & layout

| Route | Page | Access |
|-------|------|--------|
| `/login`, `/register` | Auth pages | Public |
| `/` | Dashboard (list + Kanban) | Protected |
| `/tickets/new` | Create ticket | Protected |
| `/tickets/:ticketId` | Ticket detail + comments | Protected |

`ProtectedLayout` wraps authenticated routes; unauthenticated users redirect to `/login`. Global providers nest as: `ThemeProvider` → `ToastProvider` → `AuthProvider` → `ErrorBoundary` → `Routes`.

### State management

| Concern | Mechanism |
|---------|-----------|
| Session / user | `AuthContext` + `localStorage` tokens |
| Theme (light/dark) | `ThemeProvider` + `localStorage` |
| Server data | TanStack Query + `api/*` fetchers |
| Transient UI (toasts) | `ToastContext` |
| Form state | Local component state |

### API client (`api/client.ts`)

- Base URL from `VITE_API_URL`
- Attaches `Authorization: Bearer <access_token>` on every request
- Parses `{ success, data, meta }` envelope; throws `ApiError` with `code` and `details`
- **Automatic token refresh** on `401` via `/auth/refresh`, then retries once
- `apiDownloadBlob()` for CSV export with blob + `Content-Disposition` handling

### UI patterns

- **Dashboard** — toggle list/Kanban; filter bar; debounced header search (`useLayoutSearch`)
- **Kanban** — column-per-status; drag-and-drop for admin/agent (`ticketTransitions.ts` mirrors backend rules client-side for UX only)
- **Ticket detail** — inline edit for permitted fields; comment thread; status dropdown for admin
- **Permissions** — `ticketPermissions.ts` gates UI actions; API still enforces server-side
- **Errors** — `ErrorAlert` inline, toasts for actions, `getErrorMessage()` for friendly copy

---

## Backend Design

### Stack

Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.x, Alembic, Uvicorn

### Layered architecture

```
routers/     → HTTP handlers, dependency injection, response envelopes
services/    → Business rules, RBAC, state machine, orchestration
repositories/→ SQLAlchemy queries only (no business logic)
models/      → ORM entities
schemas/     → Pydantic request/response DTOs
core/        → Config, security, deps, exceptions, middleware, responses
```

### Routers (API surface)

| Router | Prefix | Purpose |
|--------|--------|---------|
| `health` | `/api/v1/health` | Liveness + DB readiness |
| `auth` | `/api/v1/auth` | Register, login, logout, refresh, me |
| `tickets` | `/api/v1/tickets` | CRUD, list, stats, export, status, assign |
| `comments` | `/api/v1/tickets/{id}/comments` | List + create comments |
| `users` | `/api/v1/users` | Admin list/get; team members; CRUD stubs (`501`) |
| `protected` | `/api/v1/protected` | Sample authenticated route |

### Service layer highlights

**`TicketService`**

- Visibility: admin/agent see all; users see created-by or assigned-to
- Edit rules: terminal tickets (`closed`, `cancelled`) are locked
- Status changes: admin/agent only; delegates to `ticket_state_machine.validate_status_transition()`
- Assignment: admin/agent only; assignee must be admin or agent

**`AuthService`**

- bcrypt password hashing
- JWT access tokens (short TTL) + refresh tokens stored hashed in `sessions`
- Logout revokes refresh session

**`CommentService`**

- Reuses ticket visibility rules; append-only comments

**`UserService`**

- Admin list/get; team listing for assignment UI; mutation stubs raise `NotImplementedApiError`

### State machine (`services/ticket_state_machine.py`)

```
open        → in_progress, cancelled
in_progress → resolved, cancelled
resolved    → closed, cancelled
closed      → (terminal)
cancelled   → (terminal)
```

Single module is the authority; services call `validate_status_transition()` before persisting.

### Dependency injection (`core/deps.py`)

- `get_db` — SQLAlchemy session per request
- `get_current_user` — Bearer JWT validation
- `require_admin`, `require_admin_or_agent` — role guards for routers

### Response envelope (`core/responses.py`)

```json
{ "success": true, "data": { ... }, "meta": { "page": 1, "total": 42 } }
```

Errors use `{ "success": false, "error": { "code", "message", "details?" } }`.

---

## Database Design

### ER overview

```mermaid
erDiagram
  users ||--o{ tickets : creates
  users ||--o{ tickets : assigned_to
  users ||--o{ comments : writes
  users ||--o{ sessions : has
  tickets ||--o{ comments : has

  users {
    uuid id PK
    string name
    string email UK
    string password_hash
    enum role
    timestamptz created_at
    timestamptz updated_at
  }

  tickets {
    uuid id PK
    string title
    text description
    enum priority
    enum status
    uuid assigned_to_id FK
    uuid created_by_id FK
    timestamptz created_at
    timestamptz updated_at
  }

  comments {
    uuid id PK
    uuid ticket_id FK
    text message
    uuid created_by_id FK
    timestamptz created_at
  }

  sessions {
    uuid id PK
    uuid user_id FK
    string refresh_token_hash UK
    timestamptz expires_at
    timestamptz revoked_at
  }
```

### PostgreSQL enums

| Enum | Values |
|------|--------|
| `user_role` | `admin`, `agent`, `user` |
| `ticket_priority` | `low`, `medium`, `high`, `critical` |
| `ticket_status` | `open`, `in_progress`, `resolved`, `closed`, `cancelled` |

### Indexes & constraints

- `users.email` — unique index
- `tickets.status`, `tickets.assigned_to_id`, `tickets.created_by_id` — indexed for list/filter queries
- `comments.ticket_id` — indexed; `ON DELETE CASCADE` from tickets
- `sessions.refresh_token_hash` — unique; supports logout/revocation

### Migrations

- Location: `migrations/versions/`
- Initial revision: `20260718_0001_initial_schema.py`
- Applied automatically on backend startup via Alembic `upgrade head`
- **Rule:** never edit applied migrations; add new revisions for schema changes

---

## Validation Strategy

Validation is **defense in depth**: Pydantic at the API boundary, business rules in services, constraints in the database.

### Backend (Pydantic schemas)

| Entity | Rules |
|--------|-------|
| **Register** | Name 2–100 chars (trimmed); valid email; password 8–128 chars with ≥1 letter and ≥1 digit |
| **Ticket create/update** | Title 3–200; description 10–5000 |
| **Comment** | Message 1–2000 chars |
| **List query** | `search` max 200 chars; `pageSize` capped at 100 in service layer |

Custom `@field_validator` on password; `EmailStr` for emails. Request bodies use camelCase aliases where needed (`assignedToId`, `refreshToken`).

### Backend (service layer)

- State machine rejects illegal transitions (`400 INVALID_STATUS_TRANSITION`)
- RBAC rejects unauthorized actions (`403 FORBIDDEN`)
- Terminal tickets reject edits (`403 TICKET_NOT_EDITABLE`)
- Assignee must exist and have agent/admin role

### Frontend

- HTML5 + React form validation aligned with API limits (e.g. title min length)
- `getErrorMessage()` / `parseApiError()` map `422` `details[]` to per-field errors on login, register, ticket forms
- Kanban/client transition helpers prevent obviously invalid drags; server remains authoritative

### Validation error shape

```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Please fix the highlighted fields.",
    "details": [{ "field": "title", "message": "..." }]
  }
}
```

---

## Error Handling Strategy

### Backend

| Layer | Behavior |
|-------|----------|
| **Domain** | Raise `AppException` subclasses with `status_code`, `code`, `message`, optional `details` |
| **Pydantic** | `RequestValidationError` → `422 VALIDATION_ERROR` with field details |
| **HTTP 404** | Global handler → `NOT_FOUND` (no route or missing resource) |
| **Unhandled** | Log full traceback; return `500 INTERNAL_ERROR` (no stack in response) |
| **Correlation** | `RequestIdMiddleware` sets/propagates `X-Request-ID` on every response |

**Exception taxonomy** (`core/exceptions.py`): `UnauthorizedError`, `ForbiddenError`, `NotFoundError`, `ConflictError`, `ValidationError`, `InvalidStatusTransitionError`, `TicketNotEditableError`, `NotImplementedApiError`

### Frontend

| Layer | Behavior |
|-------|----------|
| **API client** | Throws `ApiError` with `code`, `message`, `details` |
| **User messaging** | `getErrorMessage()` maps codes to friendly strings; suppresses generic server text when field errors exist |
| **Forms** | `ErrorAlert` + inline field errors from `details` |
| **Actions** | Toast notifications via `ToastContext` for save/export/status failures |
| **Render crashes** | `ErrorBoundary` shows fallback UI |
| **Session expiry** | `401` triggers refresh; on failure clears tokens and redirects to login |

### Security note

Forbidden ticket access returns **404** (not 403) to avoid leaking existence of tickets the caller cannot see.

---

## Testing Strategy Link

Testing is layered across unit, integration, and frontend suites with CI enforcement.

### Local commands

```bash
# Lint (Python + frontend)
./scripts/lint.sh

# Backend — requires Postgres
DATABASE_URL=postgresql+psycopg2://ticket_user:<password>@localhost:5432/ticket_db \
  ./scripts/test-backend.sh -v --cov=app --cov-report=term-missing

# Frontend
cd apps/frontend && npm test -- --run
```

### Backend (`apps/backend/tests/`)

| Suite | Focus |
|-------|-------|
| `integration/test_auth.py` | Register, login, refresh, logout |
| `integration/test_tickets.py` | CRUD, RBAC, pagination, filters |
| `integration/test_comments.py` | Add/list, visibility |
| `integration/test_state_machine.py` | Parametrized valid/invalid transitions |
| `integration/test_export.py` | CSV content and auth |
| `integration/test_errors.py` | Error envelope shape (404, 422, 500) |
| `integration/test_users_admin.py` | Admin list, agent get, 501 stubs |
| `unit/test_ticket_state_machine.py` | Pure transition logic |
| `unit/test_csv_export.py` | CSV formatting |

Coverage gate: **≥ 70%** (`pyproject.toml` `fail_under = 70`).

### Frontend (`apps/frontend/src/__tests__/`)

Vitest tests for API client, auth error parsing, theme, ticket transitions, Kanban columns, export download, sidebar nav, and list query builders.

### CI (GitHub Actions)

Workflow: [`.github/workflows/ci.yml`](.github/workflows/ci.yml)

| Job | Checks |
|-----|--------|
| `lint` | Ruff check + format; ESLint |
| `backend` | pytest against Postgres service; Alembic migrate; coverage gate |
| `frontend` | Vitest + production `npm run build` |
| `docker` | `docker compose build` |

### Related documentation

- [README.md — Testing](README.md#testing)
- [acceptance-criteria.md — Testing](acceptance-criteria.md#testing)
- [implementation-plan.md — Phase completion checklist](implementation-plan.md#mitigation)

### Testing principles

1. **Integration tests for behavior** — especially RBAC and state machine (parametrized valid + invalid paths)
2. **Unit tests for pure logic** — state machine module, CSV formatter
3. **Frontend tests for client contracts** — error parsing, transition helpers, query builders
4. **No test DB pollution in dev** — run pytest against dedicated Postgres; CI uses ephemeral service container
5. **Lint + test before every push** — enforced via git hooks and Cursor hooks
