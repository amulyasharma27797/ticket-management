# Phase 9 — Error handling and API polish

## What it does

API errors share one JSON shape and include a request ID for support. The web app shows friendly messages via shared alerts and toasts.

## Why it is required

Consistent errors simplify debugging and avoid raw stack traces in the UI.

## Steps we took

1. Branched `cursor/phase-9-error-handling`.
2. Global exception handlers; `X-Request-ID` middleware.
3. Frontend `ErrorAlert`, toasts, `getErrorMessage()`, error boundary.
4. Tests for 404/422/500 envelopes and client parsing.

## Working example (layman flow)

```mermaid
sequenceDiagram
  participant WebApp
  participant API
  WebApp->>API: Bad request
  API-->>WebApp: Error envelope plus request ID
  WebApp-->>WebApp: Show friendly message
```

When something fails, the user sees a clear message and support can trace the incident using the request ID.

## Metadata

| Field | Value |
|-------|--------|
| **Branch** | `cursor/phase-9-error-handling` |
| **PR** | [#10](https://github.com/amulyasharma27797/ticket-management/pull/10) |
| **Status** | Complete |
| **Definition of done** | See below |
| **Key paths** | `apps/backend/app/middleware/`, `apps/frontend/src/lib/api.ts`, ErrorAlert components |
| **Tests** | `test_errors.py`, frontend client tests |

### Definition of done

- All error responses use envelope
- UI never shows raw API dumps
