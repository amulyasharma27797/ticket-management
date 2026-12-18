# Phase 0 — Scaffold and health

## What it does

The whole stack starts with one command: database, API, and web app. Health pages confirm the API is up and can reach the database; the home page shows that status.

## Why it is required

Without a running foundation, no feature work can be tested end-to-end. Assessors and developers need a reproducible Docker-based dev environment before adding business logic.

## Steps we took

1. Branched `cursor/phase-0-scaffold` from `main`.
2. Added `docker-compose.yml` wiring Postgres, FastAPI backend, and Vite React frontend.
3. Implemented `GET /api/v1/health` and `GET /api/v1/health/ready` (DB probe).
4. Scaffolded frontend with Tailwind and a simple health display.
5. Added baseline pytest and Vitest smoke tests; documented ports in `.env.example`.

## Working example (layman flow)

```mermaid
flowchart LR
  Dev[Developer]
  Compose[Docker Compose]
  API[API service]
  DB[(Database)]
  Web[Web app]
  Dev -->|"docker compose up"| Compose
  Compose --> API
  Compose --> Web
  Compose --> DB
  Web -->|"checks health"| API
  API -->|"ready check"| DB
```

A developer starts Docker Compose, opens the web app in the browser, and sees confirmation that the API and database are healthy.

## Metadata

| Field | Value |
|-------|--------|
| **Branch** | `cursor/phase-0-scaffold` |
| **PR** | [#1](https://github.com/amulyasharma27797/ticket-management/pull/1) |
| **Status** | Complete |
| **Definition of done** | See below |
| **Key paths** | `docker-compose.yml`, `apps/backend/`, `apps/frontend/`, `docker/` |
| **Tests** | `test_health.py`, Vitest smoke, manual browser check |

### Definition of done

- `docker compose up --build` succeeds
- Health endpoints return 200; ready reports DB connected
- Frontend loads and shows backend health
- pytest + Vitest pass
