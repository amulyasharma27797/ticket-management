# Assessment Documentation

---

## P39 — Submission docs batch (29 Jul 2026)

**Prompt chain (representative):**
> create candidate-info.md with template...  
> fill Primary AI Tool: Cursor Agent, dates 18 Jul – today  
> create requirements-analysis.md, acceptance-criteria.md, implementation-plan.md, design-notes.md, api-contract.md, test-strategy.md, debugging-notes.md, code-review-notes.md, reflection.md, pr-description.md

**AI response:**
- Generated each markdown file from **actual codebase** (routers, tests, phases, real issues).

**Accepted:**
- Structure per assessment template.
- Content grounded in implemented behavior, not blueprint fiction.

**Changed:**
- `candidate-info.md` dates and tool filled per my follow-up prompt.
- `acceptance-criteria.md` marked `[x]` for completed items.
- `test-strategy.md` honestly notes missing RTL/Playwright.

**Rejected:**
- Claiming CI is green on GitHub when workflow file not pushed.
- Claiming MSW/component tests exist when they do not.
- Copying blueprint test DB design as if implemented.

**Why:** Documentation prompts with verification against repo state.

---

## P40 — Prompt history (this folder)

**Prompt:**
> Group prompt history by activity under ai-prompts/. Capture prompt, AI response, accepted, changed, rejected, why. Show context, iteration, review, correction.

**AI response:**
- Created `ai-prompts/` with README + 8 activity files.

**Accepted:**
- Grouped by activity not chronological dump.
- Representative prompts including failures and rejections.

**Changed:**
- Omitted noisy "restart containers" repeats.
- Summarized Phases 5–6, 7–10 where pattern repeats Phase 4.

**Rejected:**
- Listing every chat line.
- Only success stories without rejected suggestions.

**Why:** Meta-documentation of AI usage for assessors.

---

## P41 — Stack-specific doc prompts

**Example prompt pattern used internally:**

> Generate api-contract.md from actual routers in `apps/backend/app/routers/` and Pydantic schemas. Include validation rules and error codes. Do not invent endpoints.

**AI response:**
- 22 endpoints documented with request/response JSON shapes.

**Accepted:**
- Matches Swagger and integration tests.

**Changed:**
- Added global conventions section and error code reference.

**Rejected:**
- Endpoints from blueprint not yet implemented.

**Why:** Docs must trace to code — same rule as implementation.

---

## Responsible context checklist (used throughout)

| Shared with AI | Never shared |
|--------------|--------------|
| Stack, architecture, file paths | `GITHUB_TOKEN`, passwords |
| Error messages, test output | Full `.env` contents |
| Screenshots of UI | Production secrets |
| Phase scope and DoD | Customer PII |

**Why:** Demonstrates judgment about trust boundaries when using AI on a real repo.
