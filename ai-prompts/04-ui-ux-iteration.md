# UI / UX Iteration

---

## P16 — Dashboard reference design

**Prompt (summary):**
> After logging in, landing page should show nav bar and ticket details like [attached image]. Should not be bare minimum design.

**AI response:**
- Full dashboard shell: header, sidebar, Kanban columns, right team rail, stat row, ticket cards.

**Accepted:**
- Kanban layout, search in header, role-aware UI.

**Changed:**
- Multiple layout iterations (team rail position, full-width Kanban, stat card row).
- Eventually aligned with Phase 7 dark mode / glass design system.

**Rejected:**
- Keeping simple “welcome” card post-login.

**Why:** Visual reference + iteration; not one-shot AI layout.

---

## P17 — Post-save navigation

**Prompt (summary):**
> After ticket created, route to dashboard not detail. On successful save on detail page, route to dashboard. On error, stay and show what to fix.

**AI response:**
- Navigate to `/` after create; success modal then redirect on save; `parseApiError` for field errors.

**Accepted:**
- Error path stays on page with field hints.

**Changed:**
- Added short success modal before redirect (follow-up prompt).

**Rejected:**
- Silent redirect without user feedback.

**Why:** UX correction after testing real flows.

---

## P18 — Consistent gradient / theme

**Prompt:**
> keep the colour gradient same for all pages. login/register are dark and dashboard is light

**AI response:**
- `page-gradient`, shared background components, later `ThemeProvider` for light/dark.

**Accepted:**
- Unified design tokens in `index.css`.

**Changed:**
- Phase 7 added explicit dark mode toggle instead of forcing dark everywhere.

**Rejected:**
- Leaving auth and app on mismatched palettes.

**Why:** Design consistency across routes.

---

## P19 — Admin status columns

**Prompt (summary):**
> Admin should change status to in-progress, pending, completed. Need completed/cancelled columns on FE with open, in progress, pending.

**AI response:**
- Five Kanban columns mapping API statuses; `PATCH /tickets/{id}/status`; drag-and-drop for admin/agent.

**Accepted:**
- UI labels: resolved → “Pending”, closed → “Completed”.
- Server state machine unchanged.

**Changed:**
- Drag-and-drop instead of only dropdown (later prompt).

**Rejected:**
- Letting regular users change status in UI.

**Why:** Domain + role rules clarified through iteration.

---

## P20 — Drag-and-drop broken

**Prompt:**
> drag and drop not working

**AI response:**
- Fixed drag event handlers, `TICKET_DRAG_TYPE`, column drop zones, optimistic UI refresh after API call.

**Accepted:**
- `canTransitionStatus` check before API call.

**Changed:**
- Visual drag effects added in separate prompt; kept subtle.

**Rejected:**
- Client-only status change without API call.

**Why:** Debug prompt after manual test — classic review loop.

---

## P21 — Light mode team sidebar

**Prompt:**
> the team bar on the right, does not change colour when switched to light mode

**AI response:**
- Added `dark:` Tailwind variants to `RightSidebar` (border, background, text).

**Accepted:**
- Light: `bg-white/80`; dark: `bg-slate-950/95`.

**Rejected:**
- Hardcoded dark-only sidebar colors.

**Why:** Iteration on Phase 7 theme work.

---

## P22 — Team tooltips (multi-turn)

**Prompt chain:**

1. > team members should be accurate not dummy  
2. > registered user should appear in team members  
3. > change colour of default users; hover explains default user  
4. > **don't** add "Amber = default demo users"; tooltip: "Admin User - Pre Seeded Team member"  
5. > tooltip should be good UI  
6. > first tooltip hiding behind export my ticket div  

**AI response (evolved):**
- `GET /users/team` API; `TeamMemberAvatar`; amber ring for `isDefault`; custom `Tooltip` component; `overflow-visible` + `z-40` on sidebar.

**Accepted:**
- API-backed team list; seeded users flagged `isDefault`.
- Tooltip copy exactly as specified.

**Changed:**
- Removed legend text "Amber = default demo users" per explicit rejection.
- Tooltip styling iterated (glass card, animation).

**Rejected:**
- Static dummy avatars in frontend.
- Over-explaining default users in visible UI chrome.

**Why:** Strong example of product judgment overriding AI defaults.
