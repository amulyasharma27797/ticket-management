# Phase 8 — CSV export

## What it does

Users download a CSV of tickets they created from the dashboard. Team members list powers assignee pickers.

## Why it is required

Customers need offline copies of their own requests; agents need a roster for assignment UI.

## Steps we took

1. Branched `cursor/phase-8-csv-export`.
2. `GET /tickets/export` for self-created tickets only.
3. `GET /users/team` for assignee sidebar.
4. Export button and download helper on dashboard.

## Working example (layman flow)

```mermaid
flowchart LR
  User[Customer]
  Button[Export button]
  API[Export API]
  File[CSV file]
  User --> Button --> API --> File --> User
```

A customer clicks Export my tickets and receives a spreadsheet of their submissions.

## Metadata

| Field | Value |
|-------|--------|
| **Branch** | `cursor/phase-8-csv-export` |
| **PR** | [#9](https://github.com/amulyasharma27797/ticket-management/pull/9) |
| **Status** | Complete |
| **Definition of done** | See below |
| **Key paths** | `apps/backend/app/routers/tickets.py` (export), `apps/backend/app/routers/users.py` (team) |
| **Tests** | `test_export.py` |

### Definition of done

- Export scoped to creator
- CSV downloads in browser
