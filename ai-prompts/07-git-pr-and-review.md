# Git, PR & Review

---

## P34 — GitHub token via environment (no paste in chat)

**Prompt (summary):**
> create a variable in the terminal for setting the access token. I'll put access token there and you can use the token via variable for username - amulyasharma27797

**AI response:**
- Created `scripts/git-push.sh` loading `GITHUB_TOKEN` from env or `.env` (gitignored).

**Accepted:**
- Token in `.env`, never in repo or prompts.

**Changed:**
- Fixed push ref format `BRANCH:BRANCH` when push failed (AI + user debug).

**Rejected:**
- Pasting PAT into chat or committing credential helper with token.
- Hardcoding token in script.

**Why:** Responsible context sharing — critical for assessment security narrative.

---

## P35 — Push and PR via script

**Prompt:**
> use the script, git-push.sh and use github_token and github_user from .env file and push and create a pr

**AI response:**
- Ran `./scripts/git-push.sh`; set upstream; `gh pr create` with Phase 10 body.

**Accepted:**
- Script-based push workflow.

**Changed:**
- Stashed `ci.yml` when PAT lacked `workflow` scope; documented follow-up.

**Rejected:**
- Force push to main.
- Committing `.env`.

**Why:** End-to-end ship workflow with real platform constraint.

---

## P36 — Incomplete PR body

**Prompt:**
> again, there is no what, why, alternatives, acceptance criteria in the pr

**AI response:**
- Regenerated PR description with full five-section template.

**Accepted:**
- `pull-request-template.mdc` as mandatory structure.

**Changed:**
- Updated `pr-description` skill to match template.

**Rejected:**
- Short one-paragraph PR descriptions.

**Why:** Review of AI output — process correction for all future PRs.

---

## P37 — Always use PR template rule

**Prompt:**
> use pull-request-template.mdc to create the pr ALWAYS

**AI response:**
- Reinforced in `pr-description` skill and phase-completion checklist.

**Accepted:**
- Every PR from Phase 7 onward includes Alternatives + Acceptance criteria.

**Rejected:**
- Ad-hoc PR formats.

**Why:** Codified after user caught quality gap.

---

## P38 — Code review before merge (representative)

**Prompt (via skill invocation):**
> Review phase 9 changes for bugs, security, RBAC, error envelopes

**AI response:**
- Findings: ensure 404 for hidden tickets; verify refresh clears tokens; check envelope on 422.

**Accepted:**
- Service-layer RBAC checks.
- `client.test.ts` for 401 refresh path.

**Changed:**
- Unhandled error test approach (see P29).

**Rejected:**
- Suggestion to expose detailed 500 messages in production responses.

**Why:** AI-assisted review with human severity judgment.
