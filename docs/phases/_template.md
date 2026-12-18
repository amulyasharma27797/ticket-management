# Phase N — Short title

## What it does

Plain-language outcome: what users or reviewers can see or do after this phase ships.

## Why it is required

What problem this solves; what is missing or broken without it. Link to [README roadmap](../../README.md#implementation-roadmap) or assessment goals if relevant.

## Steps we took

1. Synced `main` and branched `cursor/phase-N-<summary>`
2. …
3. Added or updated tests; ran `./scripts/lint.sh`
4. Opened PR with What / Why / Alternatives / Test cases / Acceptance criteria

## Working example (layman flow)

```mermaid
flowchart LR
  Actor[Person using the app]
  Step1[First visible step]
  Step2[Next step]
  Outcome[Expected result]
  Actor --> Step1 --> Step2 --> Outcome
```

One or two sentences walking through the happy path in everyday terms.

## Metadata

| Field | Value |
|-------|--------|
| **Branch** | `cursor/phase-N-<summary>` |
| **PR** | # (when merged) |
| **Status** | Complete / In progress |
| **Definition of done** | Bullet checklist |
| **Key paths** | `apps/backend/...`, `apps/frontend/...` |
| **Tests** | `pytest` modules, `npm test`, manual smoke |