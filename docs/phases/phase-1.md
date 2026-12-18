# Phase 1 — Database and migrations

## What it does

Persistent tables for users, tickets, comments, and sessions exist in PostgreSQL. Migrations apply automatically when the API starts.

## Why it is required

Auth, tickets, and comments need a shared schema. Alembic gives versioned, repeatable schema changes for local dev and CI.

## Steps we took

1. Branched `cursor/phase-1-database`.
2. Defined SQLAlchemy models and PostgreSQL enums (`user_role`, ticket status/priority).
3. Wired Alembic at repo-root `migrations/` with auto-upgrade on backend startup.
4. Introduced repository layer skeleton for future services.
5. Added integration tests asserting tables and enums exist.

## Working example (layman flow)

```mermaid
flowchart LR
  API[API starts]
  Migrate[Run migrations]
  DB[(PostgreSQL)]
  Tables[Users tickets comments sessions]
  API --> Migrate --> DB
  Migrate --> Tables
```

When the API boots, it applies pending migrations, creating the core tables so later phases can store real data.

## Metadata

| Field | Value |
|-------|--------|
| **Branch** | `cursor/phase-1-database` |
| **PR** | [#2](https://github.com/amulyasharma27797/ticket-management/pull/2) |
| **Status** | Complete |
| **Definition of done** | See below |
| **Key paths** | `apps/backend/app/models/`, `migrations/versions/`, `apps/backend/app/repositories/` |
| **Tests** | `test_migrations.py` |

### Definition of done

- Models match domain
- Alembic revision applies cleanly
- Integration tests green
