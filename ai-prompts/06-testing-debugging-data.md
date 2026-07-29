# Testing, Debugging & Data

---

## P28 — Port 5173 conflict

**Prompt:**
> localhost:5173 opening another application

**AI response:**
- Diagnosed port conflict; suggested `FRONTEND_PORT` / `BACKEND_PORT` in `.env` and matching `VITE_API_URL` + `CORS_ORIGINS`.

**Accepted:**
- Configurable ports (user used 5180 / 8010).

**Changed:**
- Updated local `.env` (never committed).

**Rejected:**
- Killing other app without documenting configurable ports in README.

**Why:** Environment debugging; responsible — no secrets in chat.

---

## P29 — Failing 500 error test

**Prompt (implicit):**
> Phase 9 tests failing on `test_unhandled_error_envelope`

**AI response:**
- First attempt: monkeypatch `health.health` — **still failed**.
- Second attempt: register temporary route `/api/v1/_test-boom` on app instance.

**Accepted:**
- Temporary route pattern for testing global exception handler.

**Rejected:**
- Monkeypatch on imported router function — does not affect mounted FastAPI routes reliably.

**Why:** Correction of wrong AI suggestion after `pytest` evidence.

---

## P30 — Remove dummy tickets

**Prompt:**
> remove all the dummy tickets from the database

**AI response:**
- SQL `DELETE` via `docker compose exec postgres psql`; identified test-generated emails (`user-*@example.com`).

**Accepted:**
- Cleanup of test pollution.

**Changed:**
- Narrowed deletes to test users/tickets, preserved seeded accounts.

**Rejected:**
- `DROP DATABASE` or wiping volumes without confirmation.

**Why:** Data debugging; careful scope after user asked "it also removed the ticket?" in follow-up.

---

## P31 — Dummy data returned after Phase 10

**Prompt:**
> the dummy tickets and users are again available. can you remove them

**AI response:**
- Re-ran cleanup; explained integration tests register users against dev `DATABASE_URL`.

**Accepted:**
- Manual cleanup again.

**Changed:**
- Documented in `test-strategy.md`, `debugging-notes.md` — use separate test DB.

**Rejected:**
- Ignoring recurring issue without documenting root cause.

**Why:** Validation prompt led to process improvement docs, not only SQL.

---

## P32 — Hot reload vs restart

**Prompt:**
> restart the containers automatically whenever we make changes

**AI response:**
- Clarified Docker dev mounts + Vite HMR + `UVICORN_RELOAD=true`; rebuild only when deps change.

**Accepted:**
- No redundant restart script.

**Rejected:**
- Adding watch script that restarts entire compose on every file save.

**Why:** Corrected misconception; stack-appropriate guidance.

---

## P33 — Phase completion test gate

**Prompt (implicit in workflow):**
> Before commit: run lint and tests

**AI response:**
- `./scripts/lint.sh`, `test-backend.sh`, `npm test -- --run`, Docker smoke.

**Accepted:**
- All gates before every phase PR.

**Changed:**
- Backend tests sometimes run in Docker `test` image when local venv missing.

**Rejected:**
- Pushing with failing tests "to fix in CI".

**Why:** Core validation discipline throughout project.
