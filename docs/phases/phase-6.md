# Phase 6 — State machine

## What it does

Ticket status only changes along allowed paths (for example open → in progress → resolved → closed). Closed and cancelled tickets cannot be edited further.

## Why it is required

Support workflows must be predictable. Illegal transitions are rejected server-side so the UI cannot bypass rules.

## Steps we took

1. Branched `cursor/phase-6-state-machine`.
2. Centralized transitions in `ticket_state_machine.py`.
3. Dedicated status update handling; terminal-state edit lock.
4. Parametrized tests for valid/invalid transitions.

## Working example (layman flow)

```mermaid
flowchart LR
  Open[Open]
  InProg[In progress]
  Resolved[Resolved]
  Closed[Closed]
  Open --> InProg --> Resolved --> Closed
```

An agent moves a ticket step-by-step through the workflow; attempting to skip a step or edit a closed ticket is blocked.

## Metadata

| Field | Value |
|-------|--------|
| **Branch** | `cursor/phase-6-state-machine` |
| **PR** | [#7](https://github.com/amulyasharma27797/ticket-management/pull/7) |
| **Status** | Complete |
| **Definition of done** | See below |
| **Key paths** | `apps/backend/app/services/ticket_state_machine.py`, `test_state_machine.py` |
| **Tests** | `test_state_machine.py` full matrix |

### Definition of done

- All valid transitions pass; invalid return 400
- Terminal tickets locked
