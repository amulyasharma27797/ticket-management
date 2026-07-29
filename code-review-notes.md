# Code Review Notes

Self-review and AI-assisted review performed across Phases 0–10 before each PR merge. Cursor Agent used the **code-review** skill (`.cursor/skills/code-review/SKILL.md`) plus project rules for architecture, security, and testing.

---

## AI-Assisted Review Summary

### Process

| Step | Tool / rule | Purpose |
|------|-------------|---------|
| 1 | `./scripts/lint.sh` | Ruff + ESLint gate before commit/push |
| 2 | **code-review** skill | Severity-ranked findings (critical / suggestion / nitpick) |
| 3 | **phase-completion** skill | DoD checklist per phase |
| 4 | **explore-before-change** rule | Read callers, tests, migrations before edits |
| 5 | Human smoke test | Browser or Swagger for UI/API flows |

### Overall assessment

**Approve with minor follow-ups** — The codebase meets assessment goals: clean architecture, server-enforced business rules, consistent API contract, and strong backend integration coverage. Remaining gaps (E2E, component tests, isolated test DB, full user admin CRUD) are documented and intentionally deferred.

### What AI review consistently flagged as strengths

- **Service-layer authority** — RBAC, state machine, and terminal-state locks live in `TicketService`, not routers or React components.
- **Error contract** — Unified envelope, `X-Request-ID`, global handlers, frontend `ApiError` + `getErrorMessage()`.
- **Test depth on domain rules** — Parametrized state-machine matrix in unit and integration tests.
- **Security defaults** — No secrets in repo; password hashing; refresh tokens stored hashed; CSV export scoped to self-created tickets.
- **Incremental delivery** — One phase per branch; working app after each merge.

### What AI review consistently flagged as gaps

- **Test isolation** — Integration tests commit to shared Postgres; risk of dev DB pollution.
- **Frontend test pyramid** — Utility/module tests present; few or no React component render tests.
- **TanStack Query adoption** — Documented standard; some pages still use `useEffect` + local state for fetching.
- **CI workflow** — File ready locally; push blocked until PAT `workflow` scope added.
- **Users admin** — List/get only; mutations correctly stubbed as `501` but incomplete for production.

---

## My Review Observations

### Architecture & backend

| Observation | Severity | Notes |
|-------------|----------|-------|
| Routers stay thin; services own business logic | Positive | Matches `backend-standards.mdc` |
| `ticket_state_machine.py` is single source of truth | Positive | Duplicated in frontend only for UX hints; server wins |
| Hidden tickets return `404`, not `403` | Positive | Aligns with `security-and-secrets.mdc` — no existence leak |
| `UserResponse` excludes `password_hash` | Positive | Pydantic schemas never expose ORM secrets |
| Patch endpoints split by field (`/title`, `/status`, etc.) | Suggestion | Verbose but explicit; easier validation per field |
| No repository unit tests | Low | Acceptable while integration tests cover query paths |
| `GET /users/team` returns broad list | Suggestion | Works for assignment UI; could filter to agent/admin only at API level |

### API & validation

| Observation | Severity | Notes |
|-------------|----------|-------|
| camelCase JSON via Pydantic `serialization_alias` | Positive | Consistent with frontend types |
| `422` validation `details[]` with field names | Positive | Enables inline form errors |
| Password regex enforced in schema + friendly message in handler | Positive | Good DX on register |
| Export returns raw CSV (not JSON envelope) | Acceptable | Documented in `api-contract.md`; correct for downloads |

### Frontend

| Observation | Severity | Notes |
|-------------|----------|-------|
| API client centralizes auth refresh | Positive | `client.test.ts` covers retry and token clear |
| `ticketTransitions.ts` mirrors backend rules | Positive | Prevents obviously invalid Kanban drags |
| Custom `Select` with portal | Positive | Fixes overflow clipping in dashboard |
| `Tooltip` uses absolute positioning | Suggestion | Works with `overflow-visible` on sidebar; portal would be more robust |
| Dashboard fetch logic in page component | Suggestion | Could move to TanStack Query hooks for cache/invalidation |
| No `ErrorBoundary` test | Low | Manually verified; not unit tested |

### Security

| Observation | Severity | Notes |
|-------------|----------|-------|
| `.env` gitignored; `GITHUB_TOKEN` in push script only | Positive | Token never committed |
| CORS from env config | Positive | Must stay aligned with `FRONTEND_PORT` |
| CSV formula injection escaped | Positive | `_sanitize_csv_cell` prefixes dangerous characters |
| JWT in `localStorage` | Accepted risk | Assessment scope; httpOnly cookies noted as production hardening |
| Self-registration open | Product decision | Documented in `requirements-analysis.md` clarifications |

### Testing & CI

| Observation | Severity | Notes |
|-------------|----------|-------|
| ~122 backend + 52 frontend tests | Positive | Meets phase gates |
| Coverage gate ≥ 70% | Positive | Configured in `pyproject.toml` |
| No Playwright suite | Deferred | Manual phase verification used |
| Shared dev DB for pytest | Medium | Caused real pollution incident (see `debugging-notes.md`) |

---

## Changes Made After Review

Changes applied in response to AI-assisted or self-review before merge:

| Phase / area | Finding | Change |
|--------------|---------|--------|
| **Phase 0 — Git** | Token URL push used invalid refspec | Fixed `git-push.sh` to `BRANCH:BRANCH` (`f17ceeb`) |
| **Phase 6 — State machine** | Need exhaustive transition coverage | Added parametrized unit + integration matrices |
| **Phase 6 — Terminal states** | Edits allowed on closed tickets in early drafts | `_ensure_editable()` + `TICKET_NOT_EDITABLE` |
| **Phase 7 — UI** | Select dropdown clipped in Kanban | Portaled menu to `document.body` in `Select.tsx` |
| **Phase 7 — Layout** | Team rail misaligned with filters | Moved `RightSidebar` into `DashboardPage` layout |
| **Phase 8 — Export** | CSV injection risk in Excel | `test_csv_export.py` + `_sanitize_csv_cell()` |
| **Phase 8 — Tooltips** | Team hover labels clipped | `overflow-visible` + `relative z-40` on `RightSidebar` |
| **Phase 9 — Errors** | Inconsistent error shapes across app | Global handlers, `ErrorAlert`, toasts, `getErrorMessage()` |
| **Phase 9 — Tests** | `monkeypatch` on health route unreliable | Temporary `_test-boom` route in `test_unhandled_error_envelope` |
| **Phase 9 — Client** | Token not cleared after failed refresh | `clearTokens()` on final `401` in `api/client.ts` |
| **Phase 10 — Docker** | Single-stage images not production-safe | Multi-stage Dockerfiles; non-root `app` user in production target |
| **Phase 10 — Users** | Full CRUD out of scope | `POST/PATCH/DELETE` return `501`; list/get implemented |
| **Docs** | Env port mismatch caused support burden | README troubleshooting + `.env.example` comments |

### Review-driven patterns adopted project-wide

1. **Authorize in services** — Even when routers use `require_admin`, services re-check visibility rules.
2. **Test behavior, not mocks** — Integration tests hit real Postgres for API flows.
3. **Minimal diff** — AI refactors rejected when they mixed phases or touched unrelated files.
4. **PR template** — Every PR includes What, Why, Alternatives, Test cases, Acceptance criteria.

---

## Suggestions Rejected (and why)

| Suggestion | Source | Why rejected |
|------------|--------|--------------|
| **Playwright E2E suite in Phase 10** | Blueprint / testing standards | Time and flake risk; manual smoke + integration tests sufficient for assessment DoD |
| **`@testing-library/react` component tests** | Blueprint, frontend standards | Not added to dependencies; utility tests + manual UI verification chosen to stay focused |
| **MSW for all frontend API mocking** | Frontend standards doc | `client.test.ts` mocks `fetch` directly; MSW adds dependency without clear payoff at current scale |
| **Separate `ticket_test_db` with transaction rollback** | Blueprint `conftest` design | Simpler setup used (`register_user` per test); documented as follow-up after pollution incident |
| **Full users admin CRUD** | Blueprint Phase 10 partial | Explicitly scoped as stubs (`501`); list/get delivered for dashboard/admin needs |
| **WebSocket / real-time ticket updates** | Product stretch | Out of scope; TanStack Query refetch on action is enough for v1 |
| **Optimistic locking on Kanban drag** | AI suggestion during Phase 7 | Last-write-wins acceptable; adding version columns + conflict UI is out of scope |
| **Return `403` when user cannot see a ticket** | Alternative RBAC style | Rejected per security rule — `404` avoids leaking ticket existence |
| **`docker compose exec backend pytest` as primary test path** | Early Docker workflow | Prod/dev image lacks test deps; dedicated `test` target + `test-backend.sh` instead |
| **Publish Postgres on host for all devs** | Convenience for local pytest | Port conflicts; `DATABASE_URL` to Docker network documented instead |
| **Poetry / pipenv** | Blueprint alternatives | Standard `venv` + `requirements.txt` chosen for simplicity and Docker parity |
| **Single `PATCH /tickets/{id}` for all fields** | API design alternative | Rejected — split patches give clearer validation and audit trail per field |
| **Export all visible tickets for agents** | Product clarification | Rejected — export limited to self-created tickets per requirements assumption |
| **Commit `.github/workflows/ci.yml` without `workflow` PAT scope** | Urgency to ship Phase 10 | Rejected — GitHub blocks push; stashed workflow until token updated |
| **Broad AI refactors between phases** | Agent drive-by cleanup | Rejected — violates minimal-diff rule; each PR stays phase-scoped |
| **httpOnly cookie auth** | Security hardening suggestion | Rejected for assessment — JWT + localStorage simpler for SPA; noted for production |
| **Rate limiting / brute-force lockout on login** | Security suggestion | Out of assessment scope; documented as production follow-up |

---

## Review checklist (used before each merge)

```text
[ ] ./scripts/lint.sh passes
[ ] Backend pytest green (integration + unit)
[ ] Frontend Vitest green
[ ] New behavior has tests (auth, validation, forbidden paths)
[ ] State machine changes have parametrized tests
[ ] No secrets in diff
[ ] Migrations additive only
[ ] README / api-contract updated if API changed
[ ] Manual smoke on new UI features
```

---

## Conclusion

AI-assisted review accelerated catching layout bugs, test anti-patterns, and security oversights, but **human judgment** decided scope trade-offs (stubs vs full CRUD, E2E vs integration, 404 vs 403). The highest-value review outcomes were enforcing **service-layer business rules**, **parametrized state-machine tests**, and **consistent error contracts** — not cosmetic refactors.

For a production hardening pass, priority follow-ups from review would be: isolated test database, Playwright smoke path, TanStack Query migration on dashboard, full users admin CRUD, and httpOnly session cookies.
