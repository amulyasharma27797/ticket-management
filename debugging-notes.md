# Debugging Notes

Real issues encountered during the Support Ticket Management System assessment, how they were investigated, and how they were resolved.

---

## Issue 1 — Git push failed with token-based remote URL

### Problem

Running `./scripts/git-push.sh` failed during Phase 0 with errors about invalid refspec or branch not found. The script used:

```bash
git push "${REMOTE}" -u origin "${BRANCH}"
```

When pushing to an HTTPS URL that embeds credentials (`https://user:token@github.com/...`), Git treats the first argument as the remote URL, not a named remote like `origin`. Passing `-u origin branch` as push arguments was invalid in that context.

### How I Investigated

1. Ran the script manually and read the exact `git push` error output.
2. Compared with standard `git push -u origin HEAD` against a named remote.
3. Inspected `scripts/git-push.sh` and the commit history (`f17ceeb`).

### How AI Helped

Cursor Agent identified that token URL pushes require `refs` in the form `local:remote` (e.g. `cursor/phase-0-scaffold:cursor/phase-0-scaffold`) rather than `-u origin <branch>` when the remote is a full URL.

### What I Validated

- Push succeeded to GitHub without exposing the token in shell history beyond the script.
- Branch appeared on `origin` after `git fetch`.
- Follow-up pushes worked with `./scripts/git-push.sh`.

### Final Fix

Updated `scripts/git-push.sh`:

```bash
# Before
set -- -u origin "${BRANCH}"

# After
set -- "${BRANCH}:${BRANCH}"
```

Added optional upstream tracking after push:

```bash
git branch --set-upstream-to=origin/"$(git branch --show-current)" 2>/dev/null || true
```

---

## Issue 2 — `test_unhandled_error_envelope` did not return 500

### Problem

During Phase 9, `apps/backend/tests/integration/test_errors.py::test_unhandled_error_envelope` failed. The test used `monkeypatch` to replace the `health` endpoint handler with a function that raises `RuntimeError`, expecting the global `500 INTERNAL_ERROR` handler to run. The response was still `200` or did not match the expected error envelope.

### How I Investigated

1. Ran the single failing test in isolation:

   ```bash
   pytest apps/backend/tests/integration/test_errors.py::test_unhandled_error_envelope -v
   ```

2. Confirmed the global `@app.exception_handler(Exception)` in `main.py` was registered.
3. Realized `monkeypatch.setattr(health, "health", boom)` does not reliably change the route already bound on the FastAPI app instance used by `TestClient`.

### How AI Helped

Cursor Agent suggested registering a **temporary test-only route** on the same `app` object the client uses, instead of patching an imported function after routes were mounted.

### What I Validated

- `GET /api/v1/_test-boom` returns `500` with `{ success: false, error: { code: "INTERNAL_ERROR", ... } }`.
- Full `test_errors.py` suite passes.
- No production route was left in the codebase (route added only inside the test function).

### Final Fix

```python
def test_unhandled_error_envelope(client: TestClient) -> None:
    from app.main import app

    def boom() -> dict:
        raise RuntimeError("boom")

    app.add_api_route("/api/v1/_test-boom", boom, methods=["GET"])
    response = client.get("/api/v1/_test-boom")
    # assert 500 + INTERNAL_ERROR envelope
```

---

## Issue 3 — Frontend could not reach backend API (port mismatch)

### Problem

After changing Docker host ports in `.env` (e.g. `BACKEND_PORT=8010`, `FRONTEND_PORT=5180`), the React app loaded but API calls failed with network errors or CORS failures. The browser was still calling `http://localhost:8000/api/v1`.

### How I Investigated

1. Opened browser DevTools → Network tab; confirmed requests went to port `8000`.
2. Checked `apps/frontend/src/api/client.ts` — base URL from `import.meta.env.VITE_API_URL`.
3. Verified `docker-compose.yml` passes `VITE_API_URL` at build/dev time and `.env` values for `BACKEND_PORT` / `FRONTEND_PORT`.
4. Confirmed `CORS_ORIGINS` in backend `.env` included the frontend origin on the new port.

### How AI Helped

Cursor Agent traced the Vite env chain (`VITE_API_URL` → `client.ts` → compose env) and listed all three places that must stay in sync: `BACKEND_PORT`, `VITE_API_URL`, and `CORS_ORIGINS`.

### What I Validated

- `curl http://localhost:8010/api/v1/health` returns 200.
- Frontend at `http://localhost:5180` successfully loads dashboard data.
- README troubleshooting table documents this case.

### Final Fix

Aligned `.env`:

```env
BACKEND_PORT=8010
FRONTEND_PORT=5180
VITE_API_URL=http://localhost:8010/api/v1
CORS_ORIGINS=http://localhost:5180
```

Restarted stack: `docker compose up --build`.

---

## Issue 4 — Filter dropdown clipped inside Kanban layout

### Problem

On the dashboard, the custom `Select` component’s dropdown menu was cut off inside the Kanban/filter section. Options were partially visible or not clickable.

### How I Investigated

1. Reproduced on dashboard with status/priority filters.
2. Used browser DevTools to inspect parent elements — found `overflow-hidden` / stacking contexts on board containers.
3. Read `Select.tsx` — menu was rendered inline inside the component tree.

### How AI Helped

Cursor Agent diagnosed a **CSS overflow clipping** issue and recommended portaling the dropdown to `document.body` with fixed positioning (same pattern as modals).

### What I Validated

- Dropdown opens fully above Kanban columns on all breakpoints.
- Click-outside and keyboard behavior still work.
- ESLint and Vitest still pass.

### Final Fix

Updated `Select.tsx` to use `createPortal(..., document.body)` with position calculated from the trigger’s `getBoundingClientRect()`, so the menu escapes parent `overflow` constraints.

---

## Issue 5 — Team sidebar tooltips clipped

### Problem

In Phase 8, hover tooltips on team member avatars in `RightSidebar` were truncated or invisible. Tooltips extended to the left but were clipped by the sidebar or parent flex container.

### How I Investigated

1. Hovered avatars in the right team rail on desktop (`xl` breakpoint).
2. Inspected `RightSidebar.tsx` and parent `DashboardPage` layout for `overflow-hidden`.
3. Compared with `Tooltip.tsx` — tooltips use `absolute` positioning with `z-[100]` but still respect parent overflow.

### How AI Helped

Cursor Agent searched `overflow` across layout components and suggested `overflow-visible` on the sidebar plus `relative z-40` so tooltips stack above adjacent content without portaling (lighter fix for this case).

### What I Validated

- Tooltips show full member name on hover/focus.
- Layout alignment with filter row unchanged.
- `./scripts/lint.sh` and `npm test -- --run` pass.

### Final Fix

On `RightSidebar.tsx`:

```tsx
className="relative z-40 ... overflow-visible ..."
```

Ensured dashboard board section does not apply `overflow-hidden` on the team rail wrapper.

---

## Issue 6 — GitHub Actions workflow file push blocked by PAT scope

### Problem

Phase 10 added `.github/workflows/ci.yml`. Pushing via Personal Access Token failed:

```text
refusing to allow a Personal Access Token to create or update workflow
`.github/workflows/ci.yml` without `workflow` scope
```

### How I Investigated

1. Ran `./scripts/git-push.sh` after committing the workflow file.
2. Read GitHub’s error message — explicit about missing `workflow` scope.
3. Verified other files pushed successfully when the workflow file was excluded or stashed.

### How AI Helped

Cursor Agent explained PAT scope requirements, suggested stashing the workflow file to unblock the rest of Phase 10, and documented the follow-up steps in the PR body and README.

### What I Validated

- Phase 10 feature commit (`82a99d6`) pushed without `ci.yml`.
- PR #11 created successfully.
- Local CI workflow file remains ready to push after token scope update.

### Final Fix

**Short term:** Stashed `ci.yml`, pushed Docker hardening and users admin stub, created PR #11.

**Permanent fix (manual):**

1. Edit PAT at https://github.com/settings/tokens — enable **`workflow`** scope.
2. Update `GITHUB_TOKEN` in `.env`.
3. Commit and push:

   ```bash
   git add .github/workflows/ci.yml
   git commit -m "ci(phase-10): add GitHub Actions workflow"
   ./scripts/git-push.sh
   ```

---

## Issue 7 — Integration tests polluted development database

### Problem

The dashboard showed hundreds of tickets and users (e.g. `user-a1b2c3@example.com`) that were never created manually. Counts did not match seeded data.

### How I Investigated

1. Queried Postgres: `SELECT count(*) FROM tickets;` and `SELECT count(*) FROM users;`
2. Noted emails matched pytest pattern `user-{uuid}@example.com` from `conftest.register_user()`.
3. Confirmed `./scripts/test-backend.sh` and `pytest` use the same `DATABASE_URL` as Docker dev Postgres when pointed at `localhost:5432`.

### How AI Helped

Cursor Agent traced test fixtures — each integration test registers unique users via the real API — and explained that tests commit to the shared database because there is no per-test rollback or separate `ticket_test_db`.

### What I Validated

- After cleanup (`DELETE` test users/tickets/sessions), only 3 seeded users remained.
- Documented in `test-strategy.md` as a known gap.

### Final Fix

**Immediate:** Manual SQL cleanup via `docker compose exec postgres psql`.

**Prevention (recommended):**

- Use a dedicated test database: `ticket_db_test`
- Or run pytest only inside the Docker `test` image against CI Postgres
- Document in README: do not point `DATABASE_URL` at dev DB for repeated test runs

---

## Summary

| Issue | Category | Root cause |
|-------|----------|------------|
| 1 | Git / tooling | Wrong push ref format for token URL |
| 2 | Backend tests | Monkeypatch did not affect mounted FastAPI routes |
| 3 | Config / Docker | `VITE_API_URL` out of sync with `BACKEND_PORT` |
| 4 | Frontend CSS | Dropdown clipped by `overflow` parent |
| 5 | Frontend CSS | Tooltips clipped in sidebar stacking context |
| 6 | CI / GitHub | PAT missing `workflow` scope |
| 7 | Testing / data | Shared dev DB used by integration tests |

These issues were typical of full-stack monorepo work: environment wiring, test isolation, CSS stacking contexts, and platform auth constraints. Documenting them here supports assessment review and future onboarding.
