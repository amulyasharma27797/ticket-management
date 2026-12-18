# Phase 3 — Ticket CRUD

## What it does

Signed-in users create tickets, open ticket details, and update fields (title, description, priority, assignment, status) within their permissions. Agents and admins see a Kanban board.

## Why it is required

Tickets are the core product. CRUD plus role checks in the service layer must exist before search, comments, and workflows.

## Steps we took

1. Branched `cursor/phase-3-ticket-crud`.
2. Ticket create, get, patch endpoints with RBAC in services.
3. Frontend: create form, detail page, initial Kanban columns.
4. Validation on fields; state changes for admin/agent on board.
5. Integration tests for CRUD and permission boundaries.

## Working example (layman flow)

```mermaid
flowchart LR
  User[User]
  Web[Web app]
  API[Ticket API]
  Store[(Database)]
  User -->|"create ticket"| Web
  Web --> API
  API --> Store
  API --> Web
  Web --> User
```

A customer files a support request through the web form; the ticket is saved and appears on their board or detail view.

## Metadata

| Field | Value |
|-------|--------|
| **Branch** | `cursor/phase-3-ticket-crud` |
| **PR** | [#4](https://github.com/amulyasharma27797/ticket-management/pull/4) |
| **Status** | Complete |
| **Definition of done** | See below |
| **Key paths** | `apps/backend/app/routers/tickets.py`, `apps/backend/app/services/ticket_service.py`, `apps/frontend/src/pages/` |
| **Tests** | `test_tickets.py` (CRUD subset) |

### Definition of done

- CRUD APIs work per role
- UI create + detail + Kanban functional
