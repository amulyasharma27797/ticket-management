# Phase 4 — Listing, search, and filters

## What it does

The dashboard lists tickets with paging. Users filter by status and priority and search by text from the header with debounced queries.

## Why it is required

As volume grows, scrolling one list is not enough. Server-side filters keep results accurate and fast.

## Steps we took

1. Branched `cursor/phase-4-listing-search-filters`.
2. Extended list API: pagination, `search`, `status`, `priority`.
3. Dashboard filter bar and header search wired to query params.
4. Tests for filter combinations and pagination.

## Working example (layman flow)

```mermaid
flowchart LR
  Agent[Support agent]
  Filters[Filter and search bar]
  API[List tickets API]
  Results[Matching tickets]
  Agent --> Filters
  Filters --> API --> Results --> Agent
```

An agent types a keyword and picks "open" and "high" priority; the dashboard shows only matching tickets.

## Metadata

| Field | Value |
|-------|--------|
| **Branch** | `cursor/phase-4-listing-search-filters` |
| **PR** | [#5](https://github.com/amulyasharma27797/ticket-management/pull/5) |
| **Status** | Complete |
| **Definition of done** | See below |
| **Key paths** | `apps/backend/app/routers/tickets.py`, dashboard list components |
| **Tests** | `test_tickets.py` (listing/filter) |

### Definition of done

- List API supports filters and paging
- UI reflects query state
