# Phase 5 — Comments

## What it does

Anyone with access to a ticket can read the conversation thread and add comments on the ticket detail page.

## Why it is required

Handoffs and troubleshooting need an audit trail on the ticket without changing core ticket fields.

## Steps we took

1. Branched `cursor/phase-5-comments`.
2. Nested `GET/POST /tickets/{id}/comments` with visibility rules.
3. Comment thread UI on ticket detail.
4. Tests for access and validation.

## Working example (layman flow)

```mermaid
sequenceDiagram
  participant Agent
  participant WebApp
  participant API
  Agent->>WebApp: Open ticket detail
  WebApp->>API: Fetch comments
  API-->>WebApp: Thread
  Agent->>WebApp: Post update
  WebApp->>API: New comment
  API-->>WebApp: Saved comment
```

An agent opens a ticket, reads prior notes, and posts a new comment visible to others on that ticket.

## Metadata

| Field | Value |
|-------|--------|
| **Branch** | `cursor/phase-5-comments` |
| **PR** | [#6](https://github.com/amulyasharma27797/ticket-management/pull/6) |
| **Status** | Complete |
| **Definition of done** | See below |
| **Key paths** | `apps/backend/app/routers/comments.py`, ticket detail page |
| **Tests** | `test_comments.py` |

### Definition of done

- Comments API respects ticket access
- UI shows thread and add form
