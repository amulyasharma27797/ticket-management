# AI Phase 6 — Assistant UX polish

## What it does

Hardens the **Chaser** experience that shipped incrementally in Phases 1–5:

- **Starter prompts** on an empty thread (greeting only) in popup and full-page chat.
- **Mobile-friendly** viewport popup (bottom sheet on small screens, safe-area padding on input).
- Clearer **full-page copy** about server-side memory and admin link to the flows explorer.
- Updated greeting text mentioning **confirm-before-write** agent actions.

## Why it is required

C2 demo readiness: users should discover policies, lookups, and ticket actions without a manual script. Phase 6 is UX hardening, not the first chat UI (see [incremental-ui.md](incremental-ui.md)).

## Key paths

| Area | Path |
|------|------|
| Starter chips | `AssistantStarterPrompts.tsx`, `assistantStarterPrompts.ts` |
| Chat shell | `AssistantChatPanel.tsx`, `AssistantChatPopup.tsx` |
| Full page | `AssistantPage.tsx` |
| Greeting / empty detection | `utils/assistantMessages.ts` |

## Working example

```mermaid
flowchart LR
  User[User opens Chaser]
  Greet[Greeting + Try asking chips]
  Send[Send or tap chip]
  Chaser[API + agent graph]
  User --> Greet --> Send --> Chaser
```

## Metadata

| Field | Value |
|-------|--------|
| **Branch** | `cursor/aiphase-6-assistant-ui` |
| **PR** | [#22](https://github.com/amulyasharma27797/ticket-management/pull/22) |
| **Status** | Complete |
| **C2 scenarios** | Demo UX for all assistant pillars |