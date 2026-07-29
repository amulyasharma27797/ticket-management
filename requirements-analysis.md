# Requirement Analysis

## Selected Project Option

**Support Ticket Management System** — a full-stack web application for creating, tracking, and resolving customer or internal support requests with role-based access, workflow enforcement, and a modern dashboard UI.

## My Understanding

This system is an internal or customer-facing helpdesk where end users raise support tickets, agents work and resolve them, and admins oversee the queue and team. Each ticket moves through a defined lifecycle (open → in progress → resolved → closed, with cancellation as an alternate terminal state). The backend is the source of truth for authorization, validation, and state transitions; the frontend provides a responsive dashboard with list/Kanban views, search and filters, comments, and export.

Users authenticate with email and password; sessions use JWT access tokens with refresh-token rotation. Three roles govern behavior: **user** (create and manage own tickets), **agent** (view all tickets, change status, assign, comment), and **admin** (same as agent plus user listing and future user management). Regular users see only tickets they created or are assigned to; agents and admins see the full queue.

The project is delivered incrementally in phases (0–10), each leaving the app runnable and testable. Production readiness includes Dockerized deployment, CI pipelines, structured API errors, and test coverage gates — not just feature completeness.

## Functional Requirements

### Authentication & users


| ID   | Requirement                                                                                      |
| ---- | ------------------------------------------------------------------------------------------------ |
| FR-1 | Users can register with name, email, and password.                                               |
| FR-2 | Users can log in and receive JWT access + refresh tokens.                                        |
| FR-3 | Users can refresh tokens, log out (invalidate session), and fetch their profile (`/auth/me`).    |
| FR-4 | System seeds default admin, agent, and user accounts for development/demo.                       |
| FR-5 | Admins can list all users (`GET /users`).                                                        |
| FR-6 | Admins and agents can fetch a user by ID (`GET /users/{id}`).                                    |
| FR-7 | Authenticated users can list team members (agents/admins) for assignment UI (`GET /users/team`). |
| FR-8 | User create/update/delete endpoints exist as stubs returning `501 NOT_IMPLEMENTED` (deferred).   |


### Tickets — CRUD & visibility


| ID    | Requirement                                                                                                     |
| ----- | --------------------------------------------------------------------------------------------------------------- |
| FR-9  | Any authenticated user can create a ticket with title, description, and priority.                               |
| FR-10 | Users can view ticket detail including comment count and metadata.                                              |
| FR-11 | Users can update title, description, and priority on tickets they are allowed to edit.                          |
| FR-12 | **Users** see only tickets they created or are assigned to.                                                     |
| FR-13 | **Agents and admins** see all tickets.                                                                          |
| FR-14 | Tickets in terminal states (`closed`, `cancelled`) cannot be edited (title, description, priority, assignment). |


### Tickets — workflow & assignment


| ID    | Requirement                                                                                                                                                                                                              |
| ----- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| FR-15 | Only agents and admins can change ticket status.                                                                                                                                                                         |
| FR-16 | Status transitions follow the server-enforced state machine: `open` → `in_progress` | `cancelled`; `in_progress` → `resolved` | `cancelled`; `resolved` → `closed` | `cancelled`; `closed` and `cancelled` are terminal. |
| FR-17 | Invalid transitions return `400 INVALID_STATUS_TRANSITION`.                                                                                                                                                              |
| FR-18 | Only agents and admins can assign or reassign tickets.                                                                                                                                                                   |
| FR-19 | Assignees must be agents or admins; unassign is allowed (`assigned_to_id: null`).                                                                                                                                        |


### Tickets — listing, search & export


| ID    | Requirement                                                                                        |
| ----- | -------------------------------------------------------------------------------------------------- |
| FR-20 | List tickets with pagination (`page`, `pageSize`, max 100 per page).                               |
| FR-21 | Filter by `status`, `priority`, and free-text `search` (server-side).                              |
| FR-22 | Return dashboard statistics: total count, breakdown by status and priority (`GET /tickets/stats`). |
| FR-23 | Users can export a CSV of tickets **they created** (`GET /tickets/export`).                        |


### Comments


| ID    | Requirement                                              |
| ----- | -------------------------------------------------------- |
| FR-24 | Users with visibility to a ticket can list its comments. |
| FR-25 | Users with visibility to a ticket can add comments.      |


### Frontend / UX


| ID    | Requirement                                                                         |
| ----- | ----------------------------------------------------------------------------------- |
| FR-26 | Login and register pages; dashboard and ticket routes are protected.                |
| FR-27 | Dashboard shows ticket list/Kanban with drag-and-drop status changes (admin/agent). |
| FR-28 | Debounced header search and filter bar wired to list API.                           |
| FR-29 | Ticket create and detail pages with field-level validation.                         |
| FR-30 | Dark mode toggle with persisted theme preference.                                   |
| FR-31 | Responsive layout with mobile navigation drawer.                                    |
| FR-32 | Consistent error display (inline alerts, toasts) mapped from API error envelopes.   |


### Operations


| ID    | Requirement                                                                         |
| ----- | ----------------------------------------------------------------------------------- |
| FR-33 | Health (`/health`) and readiness (`/health/ready`, DB check) endpoints.             |
| FR-34 | Database schema managed via Alembic migrations; auto-upgrade on backend startup.    |
| FR-35 | `docker compose up --build` starts Postgres, backend, and frontend with hot reload. |


## Non-Functional Requirements


| ID     | Requirement                                                                                                                            |
| ------ | -------------------------------------------------------------------------------------------------------------------------------------- |
| NFR-1  | **Architecture** — Backend clean architecture: routers → services → repositories → models; business rules in services.                 |
| NFR-2  | **API contract** — REST at `/api/v1`; JSON envelope `{ success, data }` or `{ success, error: { code, message, details } }`.           |
| NFR-3  | **Security** — JWT signing via `SECRET_KEY`; passwords hashed; RBAC enforced server-side; no secrets in source control.                |
| NFR-4  | **Observability** — `X-Request-ID` on responses for error correlation.                                                                 |
| NFR-5  | **Performance** — Paginated list API; debounced search on frontend; reasonable default page size (50, cap 100).                        |
| NFR-6  | **Reliability** — Postgres healthcheck in Docker Compose; readiness endpoint reports DB connectivity.                                  |
| NFR-7  | **Testability** — Backend integration tests (pytest); frontend unit tests (Vitest); parametrized state-machine tests.                  |
| NFR-8  | **Quality gate** — Backend coverage ≥ 70%; lint (Ruff + ESLint) on commit/push and in CI.                                              |
| NFR-9  | **Deployability** — Multi-stage Docker images; production backend runs as non-root user; CI runs lint, tests, and Docker build.        |
| NFR-10 | **Maintainability** — Conventional commits, phase branches, PR template with acceptance criteria; Cursor rules/skills for consistency. |
| NFR-11 | **Usability** — Accessible UI components (shadcn/ui); clear status labels in UI mapped to API enum values.                             |


## Assumptions

1. **Single tenant** — One organization; no multi-tenant isolation is required for this assessment.
2. **Email is unique** — One account per email address; no social/OAuth login in scope.
3. **English only** — No internationalization (i18n) required.
4. **Synchronous workflow** — No real-time WebSocket notifications; UI refreshes via TanStack Query.
5. **CSV export scope** — Export includes only tickets created by the current user, not tickets they are merely assigned to.
6. **User management** — Full admin CRUD for users is planned but intentionally stubbed (`501`) in Phase 10.
7. **Assignment targets** — Only users with `agent` or `admin` role can be assignees.
8. **Comments are append-only** — No edit or delete of comments in current scope.
9. **Development seeds** — Default users and password come from environment variables (`SEED_USERS`, `SEED_USER_PASSWORD`).
10. **Assessment delivery** — Incremental phases with working software after each phase; Docker is the primary runtime for parity.

## Clarifications (questions for a product owner)

1. **Ticket visibility for users** — Should a regular user see tickets they are assigned to but did not create? *(Currently: yes.)*
2. **Status naming** — UI maps `resolved` to “Pending” and `closed` to “Completed”. Is that the intended customer-facing language?
3. **Who can cancel?** — Can regular users cancel their own open tickets, or only agents/admins?
4. **Export scope** — Should agents/admins export all visible tickets, or only self-created tickets?
5. **Comment permissions on closed tickets** — Can users still add comments after a ticket is closed or cancelled?
6. **Password policy** — Minimum length/complexity rules beyond current validation?
7. **User registration** — Open self-registration in production, or invite-only / admin-provisioned accounts?
8. **Audit trail** — Is a history of status changes and assignments required for compliance?
9. **Attachments** — Are file uploads on tickets or comments in scope for a future phase?
10. **SLA / due dates** — Are priority-based SLAs or due dates needed?
11. **Notifications** — Email or in-app alerts on assignment, status change, or new comments?
12. **Admin user CRUD** — Priority and fields for full user management when stubs are implemented?

## Edge Cases


| Area              | Edge case                                       | Expected / implemented behavior                         |
| ----------------- | ----------------------------------------------- | ------------------------------------------------------- |
| **State machine** | Skip states (e.g. `open` → `closed`)            | Rejected with `INVALID_STATUS_TRANSITION`               |
| **State machine** | Same-status update (`open` → `open`)            | Allowed (no-op)                                         |
| **State machine** | Transition from terminal state                  | Rejected                                                |
| **Editing**       | Edit title/description on closed ticket         | `TicketNotEditableError`                                |
| **Authorization** | User tries to change status                     | `403 Forbidden`                                         |
| **Authorization** | User tries to assign ticket                     | `403 Forbidden`                                         |
| **Authorization** | User views another user's ticket (not assigned) | `404 Ticket not found` (no information leak)            |
| **Assignment**    | Assign to non-existent user                     | `404 Assignee not found`                                |
| **Assignment**    | Assign to regular `user` role                   | `403 Forbidden`                                         |
| **Assignment**    | Assign on terminal ticket                       | Not editable error                                      |
| **Listing**       | `pageSize` > 100                                | Capped at 100                                           |
| **Listing**       | Empty search/filter results                     | Empty list with correct pagination meta                 |
| **Comments**      | Comment on ticket user cannot view              | `404 Ticket not found`                                  |
| **Auth**          | Expired access token                            | `401`; client should refresh or re-login                |
| **Auth**          | Invalid refresh token / logged out session      | `401`                                                   |
| **Export**        | User with zero created tickets                  | Valid CSV with headers only                             |
| **Concurrency**   | Two agents drag same card to different columns  | Last write wins (no optimistic locking in v1)           |
| **Kanban**        | Regular user drags card                         | UI should not offer drag; API would reject if attempted |
| **DB**            | Postgres not ready on startup                   | Readiness endpoint fails until DB is up                 |
| **Users admin**   | Admin calls POST/PATCH/DELETE user              | `501 NOT_IMPLEMENTED`                                   |


