# AI Prompt History

**Tool:** Cursor Agent  
**Project:** Support Ticket Management System  
**Period:** 18 July 2026 – 29 July 2026  
**Candidate:** Amulya Sharma

This folder documents **representative prompts** grouped by activity. It is not every chat turn — it shows how AI was used with context, iteration, review, correction, and responsible judgment.

## How to read each entry

| Field | Meaning |
|-------|---------|
| **Prompt** | What I asked (verbatim or summarized) |
| **AI response** | What the agent proposed or delivered |
| **Accepted** | What I kept as-is |
| **Changed** | What I modified after review |
| **Rejected** | What I declined and why |

## Activity index

| File | Activities covered |
|------|-------------------|
| [01-planning-and-blueprint.md](01-planning-and-blueprint.md) | Initial blueprint, migrations, venv, test strategy |
| [02-tooling-rules-and-workflow.md](02-tooling-rules-and-workflow.md) | Cursor rules/skills, lint, harness, phase gates |
| [03-implementation-phases.md](03-implementation-phases.md) | Phase 0–10 kickoffs, sync-with-main, stack guidance |
| [04-ui-ux-iteration.md](04-ui-ux-iteration.md) | Dashboard design, Kanban, dark mode, tooltips |
| [05-validation-errors-and-domain.md](05-validation-errors-and-domain.md) | Field errors, state machine, RBAC |
| [06-testing-debugging-data.md](06-testing-debugging-data.md) | Tests, port conflicts, DB cleanup, failing tests |
| [07-git-pr-and-review.md](07-git-pr-and-review.md) | Push script, PR template, secrets handling |
| [08-assessment-documentation.md](08-assessment-documentation.md) | Submission docs, reflection, API contract |

## Principles demonstrated

- **Context setting** — stack, architecture, phase scope, “explore before change”
- **Iteration** — validation errors, tooltip UI, drag-and-drop fixes
- **Review** — rejected drive-by refactors, incomplete PR bodies, wrong test approach
- **Stack-specific guidance** — FastAPI envelopes, Alembic at repo root, Ruff/ESLint gates
- **Testing & validation** — phase completion checklist, pytest before push
- **Responsible context** — `GITHUB_TOKEN` in `.env` only, never in prompts or commits

## What is intentionally omitted

- Repetitive “restart containers” / “commit and push” without new decisions
- System-generated handoff messages
- Full pasted AI code blocks (see git history instead)
