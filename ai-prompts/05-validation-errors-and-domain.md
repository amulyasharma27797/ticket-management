# Validation, Errors & Domain Rules

---

## P23 — Field-level validation on register

**Prompt:**
> when a user registers and something fails like validation. There is a generic error, user should know which field or what validation failed

**AI response:**
- Map API `422` `details[]` to per-field errors on `RegisterPage`; improve backend validation handler field names.

**Accepted:**
- `parseApiError()` → `fieldErrors` record on forms.

**Changed:**
- Custom messages for password/email in `main.py` `_clean_validation_message`.

**Rejected:**
- Generic alert only: "Request validation failed".

**Why:** User-reported bug; iteration required.

---

## P24 — "Request validation failed" still showing

**Prompt:**
> Request validation failed - still this comes up

**AI response:**
- Updated `getAuthErrorMessage` / `parseApiError` to prefer field-level messages; suppress generic envelope text when `details` exist.

**Accepted:**
- `GENERIC_VALIDATION_MESSAGES` set to filter unhelpful server strings.

**Changed:**
- Frontend maps `body.email` → `email` field key.

**Rejected:**
- Leaving raw Pydantic loc paths visible to users.

**Why:** Second iteration — shows I verified in browser, not only accepted first fix.

---

## P25 — Status change BE + FE plan

**Prompt (summary):**
> plan and implement: (1) how to change ticket status open → in-progress/pending/completed/cancelled from BE and FE; (2) dashboard layout — welcome section full width, Kanban in scroll area below.

**AI response:**
- Documented state machine; `PATCH /tickets/{id}/status`; Kanban columns; layout restructure.

**Accepted:**
- Dedicated status endpoint (not generic PATCH).
- `validate_status_transition()` in service layer.

**Changed:**
- Layout adjusted again per follow-up prompts (stats row, filter alignment).

**Rejected:**
- Updating status via generic ticket PATCH without transition validation.

**Why:** Stack-specific domain design; server as source of truth.

---

## P26 — Select dropdown clipped

**Prompt (implicit via bug report during Phase 7):**
> Dropdown clipped inside Kanban section

**AI response:**
- Portal `Select` menu to `document.body` with fixed positioning.

**Accepted:**
- `createPortal` pattern.

**Rejected:**
- Only increasing z-index without escaping overflow parent.

**Why:** CSS debugging; AI suggested root cause correctly after inspecting layout.

---

## P27 — Phase 9 error handling

**Prompt:**
> implement phase 9

**AI response:**
- `RequestIdMiddleware`, global 404/500 handlers, `ErrorAlert`, `ToastProvider`, `ErrorBoundary`, client refresh logic.

**Accepted:**
- `INTERNAL_ERROR` never leaks stack trace.
- `X-Request-ID` on all responses.

**Changed:**
- Fixed `test_unhandled_error_envelope` — rejected monkeypatch approach (see P29).

**Rejected:**
- Inconsistent error shapes per router.

**Why:** Cross-cutting concern; required test fixes before merge.
