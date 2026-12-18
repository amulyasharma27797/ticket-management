# Phase 2 — Authentication

## What it does

People can register, log in, and stay signed in with secure tokens. The dashboard and ticket pages are only available when logged in. Demo admin, agent, and user accounts are seeded.

## Why it is required

Ticket visibility and actions depend on role. JWT + refresh sessions are the gate for every protected API and UI route.

## Steps we took

1. Branched `cursor/phase-2-auth`.
2. Built auth router: register, login, logout, refresh, me.
3. Stored hashed passwords and refresh sessions; issued access/refresh JWTs.
4. Seeded admin/agent/user from environment variables.
5. Added React login/register, AuthContext, and protected routing.

## Working example (layman flow)

```mermaid
sequenceDiagram
  participant User
  participant WebApp
  participant API
  participant DB
  User->>WebApp: Enter email and password
  WebApp->>API: Login request
  API->>DB: Verify credentials
  DB-->>API: User record
  API-->>WebApp: Access token
  WebApp-->>User: Open dashboard
```

A user signs in on the web app; the API validates their password and returns a token; the app then opens the ticket dashboard.

## Metadata

| Field | Value |
|-------|--------|
| **Branch** | `cursor/phase-2-auth` |
| **PR** | [#3](https://github.com/amulyasharma27797/ticket-management/pull/3) |
| **Status** | Complete |
| **Definition of done** | See below |
| **Key paths** | `apps/backend/app/routers/auth.py`, `apps/backend/app/services/auth_service.py`, `apps/frontend/src/contexts/AuthContext.tsx` |
| **Tests** | `test_auth.py`, manual login/register |

### Definition of done

- JWT auth works for all auth endpoints
- Protected routes reject anonymous users
- Seed users login in browser
