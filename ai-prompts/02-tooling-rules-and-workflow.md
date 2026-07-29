# Tooling, Rules & Workflow

---

## P5 — Cursor rules and skills

**Prompt (summary):**
> Create Project Overview Rule and other suggested rules. Before any code changes, know the codebase and act as senior engineer. Add skills for: conventional commit messages, PR descriptions, code review, refactoring, code generation. Include commit format rules (types, 72 chars, imperative).

**AI response:**
- Created `.cursor/rules/` (project-overview, explore-before-change, backend/frontend standards, testing, security).
- Created `.cursor/skills/` (git-commit-messages, pr-description, code-review, etc.).

**Accepted:**
- `explore-before-change` always-on rule.
- Conventional commit skill format.
- Security rule: no secrets in repo.

**Changed:**
- Moved `.cursor` inside `ticket-management/` project root (next prompt).
- Expanded PR skill later to match `pull-request-template.mdc` (What, Why, Alternatives, Test cases, Acceptance criteria).

**Rejected:**
- Applying rules outside project directory.

**Why:** Process investment upfront; governed all later AI output.

---

## P6 — Move `.cursor` into project

**Prompt:**
> move the .cursor folder inside the project main directory

**AI response:**
- Relocated `.cursor/` under `ticket-management/ticket-management/`.

**Accepted:** Full relocation.

**Why:** Repo-scoped AI config travels with the project.

---

## P7 — Harness, lint, hooks

**Prompt (summary):**
> Add `./harness` for simultaneous BE+FE local dev (gitignored). Add Ruff + ESLint with skills; run automatically before commit/push and commit message generation.

**AI response:**
- `harness.example`, `scripts/lint.sh`, `.githooks/`, `ruff-lint` and `eslint-check` skills, Cursor `lint-before-git.sh` hook.

**Accepted:**
- Lint gate before git operations.
- Harness as optional local orchestrator.

**Changed:**
- User copies `harness.example` → `./harness` locally (not committed).

**Rejected:**
- Committing personal `harness` / `harness.config`.

**Why:** Stack-specific quality gates; matches senior workflow.

---

## P8 — Phase completion workflow

**Prompt (summary):**
> With each phase completed, test thoroughly with test cases locally, then push each phase to git.

**AI response:**
- Added `phase-completion` skill, README workflow, push checklist (lint → tests → smoke → commit).

**Accepted:**
- One branch per phase; no push until green locally.

**Changed:**
- Added `git-sync-with-main` rule in Phase 3 (separate prompt).

**Rejected:**
- Batching multiple phases in one PR.

**Why:** Defines validation discipline for every phase.

---

## P9 — Remove redundant docs folder

**Prompt:**
> remove the docs/* since we are already tracing changes via readme and cursor plan file

**AI response:**
- Removed planned `docs/` tree; blueprint referenced from README/plan.

**Accepted:** Single source of truth in README + plan.

**Rejected:**
- Duplicate `TICKET_SYSTEM_BLUEPRINT.md` in repo (later assessment docs added at root intentionally for submission).

**Why:** Avoid doc drift; later assessment required separate markdown files at submission time.
