# Test Strategy

## Test Scope

This project uses a **testing pyramid** with emphasis on backend integration tests (real HTTP + PostgreSQL) and frontend unit/module tests for pure logic and the API client.

| Layer | Tool | Location | Purpose |
|-------|------|----------|---------|
| **Backend unit** | pytest | `apps/backend/tests/unit/` | Pure functions with no I/O |
| **Backend integration** | pytest + FastAPI `TestClient` | `apps/backend/tests/integration/` | Full request/response cycle against Postgres |
| **Frontend unit / module** | Vitest | `apps/frontend/src/__tests__/` | Utils, API client, transition helpers |
| **Lint** | Ruff + ESLint | `./scripts/lint.sh` | Static analysis gate |
| **CI** | GitHub Actions | `.github/workflows/ci.yml` | Lint, pytest+coverage, Vitest, Docker build |
| **Manual / smoke** | Browser, Swagger, `./harness smoke` | — | Phase DoD and UI flows |

### In scope

- Authentication flows (register, login, refresh, logout, protected routes)
- Ticket CRUD, listing, filters, pagination, RBAC visibility
- Ticket state machine (valid/invalid transitions, terminal edit lock)
- Comments (add, list, visibility)
- CSV export (content, self-scope, auth)
- Dashboard stats (counts, role scoping)
- Users admin (list, get, 501 stubs)
- Team members API
- Error envelopes, `X-Request-ID`, validation responses
- Schema migrations and enum existence
- Frontend API client (token attach, refresh retry, error parsing)

### Out of scope (documented below)

- End-to-end browser automation (Playwright)
- React component rendering tests (`@testing-library/react`)
- Load/performance testing
- Security penetration testing

### Quality gates

```bash
./scripts/lint.sh
DATABASE_URL=postgresql+psycopg2://ticket_user:<password>@localhost:5432/ticket_db ./scripts/test-backend.sh -v --cov=app
cd apps/frontend && npm test -- --run
```

- Backend coverage: **≥ 70%** (`pyproject.toml` `fail_under = 70`)
- CI runs the same suites on every PR and push to `main`

### Test infrastructure

- **Fixtures:** `apps/backend/tests/conftest.py` — session-scoped Alembic migrate, per-test `TestClient`, `auth_headers` factory
- **Isolation:** Unique emails per test via `uuid`; tests create their own data
- **Migrations:** Applied before integration suite; can skip with `SKIP_MIGRATIONS=1`

---

## Unit Tests

Pure logic with **no database or HTTP**. Fast, deterministic, no external dependencies.

### Backend (`apps/backend/tests/unit/`)

| File | What it tests |
|------|---------------|
| `test_ticket_state_machine.py` | `validate_status_transition()`, `get_allowed_transitions()` — parametrized valid/invalid pairs, same-status no-op, terminal states |
| `test_csv_export.py` | `format_tickets_csv()` — headers, row content, empty list, CSV formula-injection escaping (`=`, `+`, `-`, `@`) |

**Why unit here:** State machine and CSV formatting are pure functions; parametrized tests give exhaustive transition coverage without DB setup cost.

### Frontend (`apps/frontend/src/__tests__/`)

Vitest tests for **stateless modules** (not React component trees):

| File | What it tests |
|------|---------------|
| `ticketTransitions.test.ts` | `canTransitionStatus`, `getAllowedTransitions`, `getStatusSelectOptions` — mirrors backend state machine |
| `ticketListQuery.test.ts` | `buildTicketListQuery()` — query string for filters/pagination |
| `authErrors.test.ts` | `parseApiError`, `getAuthErrorMessage` — field errors, friendly codes |
| `client.test.ts` | `apiFetch` — Bearer header, error envelope → `ApiError`, 401 refresh retry, token clear on refresh failure |
| `download.test.ts` | `parseContentDispositionFilename` for CSV export |
| `theme.test.ts` | Theme persistence helpers (`getStoredTheme`, `applyTheme`) |
| `teamMembers.test.ts` | Team member list sorting/defaults |
| `userInitials.test.ts` | Avatar initials from name |
| `sidebarNav.test.ts` | Nav item visibility by role |
| `scaffold.test.ts` | Vitest harness smoke |

**Mocking:** `fetch` and `localStorage` stubbed in `client.test.ts`; no live backend required.

---

## Component Tests

**Current approach:** The frontend test suite does **not** use `@testing-library/react` component render tests. UI behavior is validated through:

1. **Module tests** for permissions, transitions, and query builders used by components
2. **Manual testing** during phase completion (dashboard, Kanban, forms, dark mode)
3. **Production build** in CI (`npm run build`) as a compile-time check

### What would qualify as component tests (not yet implemented)

| Component / area | Suggested test |
|------------------|----------------|
| `ProtectedRoute` | Redirect to `/login` when unauthenticated |
| `TicketForm` | Field validation messages on submit |
| `KanbanBoard` | Drag disabled for `user` role |
| `ErrorAlert` | Renders message from `ApiError` |
| `CommentList` | Submit disabled on empty message |

**Why deferred:** Assessment priority was backend correctness (RBAC, state machine) and API integration coverage; UI is exercised manually and via utility tests that components depend on.

---

## API / Integration Tests

Full-stack HTTP tests using FastAPI `TestClient` against a real PostgreSQL database (`apps/backend/tests/integration/`).

### Auth (`test_auth.py`)

- Register success and duplicate email (`409`)
- Weak password validation (`422`)
- Login success / wrong password
- `/auth/me` authenticated and unauthenticated
- Refresh token rotation; revoked refresh rejected
- Logout invalidates session
- Protected route ping

### Tickets (`test_tickets.py`)

- Create, get, update title/description/priority
- Unauthenticated and validation failures
- Get forbidden (user cannot see other's ticket) → `404`
- List with status, priority, search (title + description), pagination
- User visibility with filters
- Status update: admin, agent, user forbidden
- Status follows state machine; invalid transition → `400`
- Reassign: agent success; user forbidden

### State machine (`test_state_machine.py`)

- Parametrized **valid** transitions (all allowed edges)
- Parametrized **invalid** transitions (all disallowed edges)
- Same-status no-op allowed
- Edit title/description/priority forbidden on `closed` and `cancelled`

### Comments (`test_comments.py`)

- Add and list comments
- Empty message rejected (`422`)
- Forbidden when ticket not visible
- Unauthenticated rejected

### Export (`test_export.py`)

- CSV headers and row content
- Only self-created tickets included (even for admin)
- Unauthenticated rejected
- Empty export when no tickets

### Stats (`test_ticket_stats.py`)

- Counts by status and priority
- User-scoped stats vs admin view
- Unauthenticated rejected

### Team (`test_team.py`)

- Team list includes registered agents/admins
- Unauthenticated rejected

### Users admin (`test_users_admin.py`)

- List users: admin only
- Get user: admin/agent; user forbidden
- Not found user
- Create user stub → `501`

### Errors (`test_errors.py`)

- Validation error envelope (`422`)
- Not found (`404`), forbidden (`403`), unauthenticated (`401`)
- Unhandled error → `500 INTERNAL_ERROR` (via temporary test route)
- `X-Request-ID` generated and echoed

### Health & migrations

- `test_health.py` — liveness and readiness envelopes
- `test_migrations.py` — tables and PostgreSQL enums exist

### Integration test principles

1. **Happy path + auth + validation + forbidden** for every new endpoint
2. **Register fresh users** per test to avoid order dependencies
3. **Assert response envelope** shape, not just status code
4. **State machine** always parametrized (mandatory per project rules)

---

## Edge Case Tests

Explicit edge cases covered in the suite:

| Area | Edge case | Test location |
|------|-----------|---------------|
| **State machine** | Skip states (e.g. `open` → `closed`) | `test_state_machine.py`, `test_ticket_state_machine.py` |
| **State machine** | Same-status update | Both unit and integration |
| **State machine** | Terminal states have no outgoing transitions | Unit `test_get_allowed_transitions_terminal_states` |
| **Editing** | Patch title/description/priority on closed/cancelled | `test_state_machine.py` |
| **RBAC** | User cannot see another user's ticket | `test_tickets.py` → `404` not `403` |
| **RBAC** | User cannot change status or assign | `test_tickets.py` |
| **RBAC** | Admin export still scoped to self-created only | `test_export.py` |
| **Auth** | Duplicate email on register | `test_auth.py` |
| **Auth** | Refresh after logout fails | `test_auth.py` |
| **Auth** | Weak password | `test_auth.py` |
| **Comments** | Whitespace-only message | `test_comments.py` |
| **Export** | Zero tickets → headers-only CSV | `test_export.py` |
| **Export** | CSV formula injection in cell values | `test_csv_export.py` |
| **Pagination** | Page size and total pages meta | `test_tickets.py` |
| **Errors** | Request ID propagation | `test_errors.py` |
| **Users** | Admin CRUD stubs return `501` | `test_users_admin.py` |
| **Frontend** | Token refresh failure clears storage | `client.test.ts` |
| **Frontend** | All invalid transition pairs rejected in UI helper | `ticketTransitions.test.ts` |

### Edge cases tested manually (not automated)

- Kanban drag-and-drop across columns
- Dark mode persistence across page reload
- Mobile navigation drawer
- Concurrent edits by two agents (last-write-wins)
- Large ticket lists in browser performance

---

## Tests Not Covered (and why)

| Gap | Reason |
|-----|--------|
| **E2E / Playwright** | Optional per project blueprint; manual phase verification used instead; adds CI time and flake risk for assessment scope |
| **React component render tests** | No `@testing-library/react` dependency; logic extracted to testable utils; manual UI verification per phase |
| **Repository layer in isolation** | Repositories are thin SQLAlchemy wrappers; covered indirectly via integration tests |
| **Service layer unit tests with mocks** | Services tested through HTTP integration tests; trade-off for realism over mock-heavy unit suite |
| **Full users admin CRUD** | Endpoints are `501` stubs; tests assert stub behavior only |
| **Email / notification delivery** | Feature not in scope |
| **File attachments** | Feature not in scope |
| **WebSocket / real-time updates** | Feature not in scope; TanStack Query polling/refetch not load-tested |
| **Multi-tenant isolation** | Single-tenant assumption |
| **Load / stress testing** | Out of assessment scope |
| **Security scanning (OWASP ZAP, etc.)** | Out of scope; basic RBAC and auth covered in integration tests |
| **Docker image runtime tests** | CI builds images but does not run full compose smoke in pipeline |
| **Frontend visual regression** | No Percy/Chromatic; dark mode verified manually |
| **Accessibility (a11y) automated audits** | No axe-core tests; shadcn/ui provides baseline patterns |
| **Harness script automated tests** | `./harness smoke` is manual/optional, not in pytest/Vitest |
| **Separate test database enforcement** | Documented recommendation; dev DB pollution possible if tests run against shared Postgres without cleanup |
| **Assign to non-existent user / assign to `user` role** | Partially covered via service logic; explicit integration test for invalid assignee could be added |
| **Comment on closed ticket** | Not restricted in current implementation; no test because behavior is intentionally allowed |

### Recommended follow-ups (post-assessment)

1. Add Playwright smoke: login → create ticket → comment → export
2. Add `@testing-library/react` tests for `ProtectedRoute`, `TicketForm`, `KanbanBoard`
3. Dedicated test Postgres in CI/dev (`ticket_db_test`) to prevent dev data pollution
4. Integration tests for invalid assignee (`404` / `403`) when user CRUD is implemented
5. Contract tests against `api-contract.md` (optional OpenAPI snapshot testing)

### Related documentation

- [design-notes.md — Testing Strategy Link](design-notes.md#testing-strategy-link)
- [acceptance-criteria.md — Testing](acceptance-criteria.md#testing)
- [README.md — Testing](README.md#testing)
- [.cursor/rules/testing-standards.mdc](.cursor/rules/testing-standards.mdc)
