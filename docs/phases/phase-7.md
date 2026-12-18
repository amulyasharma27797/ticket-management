# Phase 7 — Dashboard, dark mode, responsive UI

## What it does

The dashboard shows ticket counts/stats, supports drag-and-drop status changes for staff, dark/light theme with persistence, and a mobile-friendly navigation drawer.

## Why it is required

Day-to-day use needs at-a-glance metrics and a polished UX across devices.

## Steps we took

1. Branched `cursor/phase-7-dashboard-dark-mode`.
2. `GET /tickets/stats` for dashboard metrics.
3. Kanban drag-and-drop polish for admin/agent.
4. Theme toggle with localStorage; responsive nav drawer.

## Working example (layman flow)

```mermaid
flowchart LR
  Staff[Staff member]
  Board[Kanban board]
  Stats[Dashboard stats]
  Theme[Theme toggle]
  Staff --> Board
  Staff --> Stats
  Staff --> Theme
```

A support lead opens the dashboard, sees open-ticket counts, drags a card to another column, and switches to dark mode on mobile.

## Metadata

| Field | Value |
|-------|--------|
| **Branch** | `cursor/phase-7-dashboard-dark-mode` |
| **PR** | [#8](https://github.com/amulyasharma27797/ticket-management/pull/8) |
| **Status** | Complete |
| **Definition of done** | See below |
| **Key paths** | `apps/backend/app/routers/tickets.py` (stats), frontend dashboard/Kanban/theme |
| **Tests** | Stats integration smoke, manual responsive check |

### Definition of done

- Stats API accurate
- DnD updates status for allowed roles
- Theme persists
