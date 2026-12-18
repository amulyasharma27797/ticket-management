# Phase 10 — Production readiness

## What it does

CI runs lint and tests on every push. Production Docker images are hardened (non-root backend). Admins can list users; full user CRUD returns not-implemented stubs.

## Why it is required

Assessment and real deployment need automated quality gates and a clear path to production containers.

## Steps we took

1. Branched `cursor/phase-10-production`.
2. GitHub Actions: lint, pytest+coverage, frontend test/build, Docker build.
3. Multi-stage Dockerfiles; non-root production backend user.
4. `GET /users` admin endpoints; POST/PATCH/DELETE → 501 stubs.
5. `scripts/test-backend.sh`; coverage `fail_under = 70`; README CI section.

## Working example (layman flow)

```mermaid
flowchart LR
  Dev[Developer push]
  CI[GitHub Actions]
  Lint[Lint]
  Tests[Tests]
  Build[Docker build]
  Dev --> CI
  CI --> Lint
  CI --> Tests
  CI --> Build
```

A developer pushes code; CI verifies style, tests, and that images still build before merge to main.

## Metadata

| Field | Value |
|-------|--------|
| **Branch** | `cursor/phase-10-production` |
| **PR** | [#11](https://github.com/amulyasharma27797/ticket-management/pull/11) |
| **Status** | Complete |
| **Definition of done** | See below |
| **Key paths** | `.github/workflows/`, `docker/`, `apps/backend/app/routers/users.py`, `scripts/test-backend.sh` |
| **Tests** | Full pytest suite, CI workflow |

### Definition of done

- CI green on main
- Coverage gate met
- Production images build
