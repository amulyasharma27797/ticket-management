# Acceptance Criteria

Checklist for the **Support Ticket Management System** assessment submission. Items marked `[x]` are implemented and verified locally unless noted.

## Core

- [x] `docker compose up --build` starts Postgres, backend, and frontend without manual steps
- [x] Health endpoint `GET /api/v1/health` returns `200`
- [x] Readiness endpoint `GET /api/v1/health/ready` reports database connectivity
- [x] Users can register, log in, log out, refresh tokens, and fetch profile (`/auth/*`)
- [x] JWT access + refresh tokens with persistent sessions in the database
- [x] Three roles supported: `admin`, `agent`, `user` (seeded accounts available)
- [x] Authenticated users can create tickets with title, description, and priority
- [x] Users can view ticket detail, list tickets, and update title/description/priority where permitted
- [x] Role-based ticket visibility: users see own/assigned tickets; agents/admins see all
- [x] Agents and admins can change ticket status via dedicated status endpoint
- [x] Server-enforced ticket state machine with terminal states `closed` and `cancelled`
- [x] Agents and admins can assign tickets to agents/admins or unassign
- [x] Ticket listing supports pagination, `search`, `status`, and `priority` filters
- [x] Dashboard stats endpoint returns totals by status and priority
- [x] Comments can be added and listed on visible tickets
- [x] CSV export returns tickets created by the current user
- [x] Admin can list users; admin/agent can get user by ID; user CRUD mutations return `501` stub
- [x] Team members endpoint supports assignment UI (`GET /users/team`)
- [x] Frontend: protected routes, login/register, dashboard, ticket create/detail
- [x] Frontend: Kanban board with drag-and-drop status changes (admin/agent)
- [x] Frontend: debounced search, filter bar, dark mode, mobile navigation
- [x] Frontend: export button downloads CSV for current user
- [x] Multi-stage Docker images with non-root production backend target
- [x] Alembic migrations apply on backend startup; schema version-controlled

## Validation

- [x] Registration validates name (2–100 chars), email format, password (8–128 chars)
- [x] Ticket create/update validates title (3–200 chars) and description (10–5000 chars)
- [x] Comment body validates length (1–2000 chars)
- [x] Invalid request bodies return `422` with `VALIDATION_ERROR` and field-level `details`
- [x] Search query capped at 200 characters
- [x] List pagination: `pageSize` capped at 100
- [x] Status transitions validated server-side; illegal moves return `400 INVALID_STATUS_TRANSITION`
- [x] Assignment rejects non-existent users (`404`) and non-agent/admin assignees (`403`)
- [x] Terminal tickets (`closed`, `cancelled`) reject field edits with `TICKET_NOT_EDITABLE`
- [x] Frontend forms show field-level validation errors aligned with API rules
- [x] Pydantic schemas use consistent camelCase aliases for JSON responses

## Error Handling

- [x] All API responses use envelope: `{ success: true, data }` or `{ success: false, error: { code, message, details? } }`
- [x] `X-Request-ID` header present on responses for correlation
- [x] Global handlers for `404`, `422`, unhandled `500`, and domain `AppException` types
- [x] Auth errors return `401 UNAUTHORIZED` without leaking account existence
- [x] Forbidden actions return `403 FORBIDDEN` with clear message
- [x] Missing resources return `404 NOT_FOUND` (including tickets the caller cannot view)
- [x] Duplicate email on register returns `409 CONFLICT`
- [x] Unhandled server errors return generic `500 INTERNAL_ERROR` (no stack trace in response)
- [x] Frontend `getErrorMessage()` maps API errors to user-friendly text
- [x] Frontend `ErrorAlert` and toast notifications for API failures
- [x] React `ErrorBoundary` catches unexpected render errors
- [x] Stub admin user mutations return `501 NOT_IMPLEMENTED`

## Testing

- [x] `./scripts/lint.sh` passes (Ruff + ESLint)
- [x] Backend integration tests: auth, tickets, comments, state machine, export, stats, team, users admin, errors, health, migrations
- [x] Backend unit tests: state machine transitions, CSV export formatting
- [x] State machine covered with parametrized valid and invalid transition tests
- [x] Terminal-state edit lock verified in integration tests
- [x] Frontend Vitest suite passes (auth errors, client, theme, transitions, export download, etc.)
- [x] `./scripts/test-backend.sh` runs pytest against Postgres with Alembic migrations
- [x] Backend coverage configured with `fail_under = 70` in `pyproject.toml`
- [x] GitHub Actions CI: lint job (Ruff + ESLint)
- [x] GitHub Actions CI: backend pytest with Postgres service and coverage gate
- [x] GitHub Actions CI: frontend Vitest + production build
- [x] GitHub Actions CI: `docker compose build`
- [x] Pre-commit / pre-push git hooks run lint via `./scripts/lint.sh`

## Documentation

- [x] `README.md` covers features, tech stack, quick start, project structure, and env vars
- [x] README documents ticket state machine and status UI ↔ API mapping
- [x] README includes API curl examples (register, login, create ticket, list, export)
- [x] README phase roadmap (0–10) with completion status
- [x] README testing, linting, CI, harness, and troubleshooting sections
- [x] `candidate-info.md` with candidate details, project summary, tools, and setup
- [x] `requirements-analysis.md` with functional/non-functional requirements, assumptions, and edge cases
- [x] `acceptance-criteria.md` (this file)
- [x] `.env.example` documents required environment variables (no secrets committed)
- [x] `migrations/README.md` documents migration conventions
- [x] Cursor rules and skills document architecture, PR template, and phase workflow
- [x] Swagger/OpenAPI available at `/api/v1/docs` when backend is running
