# AI Phase N — Short title

## What it does

Plain-language outcome for the C2 assistant capability delivered in this phase.

## Why it is required

Maps to [C2-assessment.pdf](../../C2-assessment.pdf) pillar or scenario; what earlier phases leave unfinished.

**Data rules:** RAG ← synthetic KB only · MCP ← live tickets via app RBAC · Memory ← separate from KB and tickets.

## Steps we took

1. Synced `main` and branched `cursor/aiphase-N-<summary>`
2. …
3. Updated this file before merge (phase-completion DoD)
4. PR with full template sections

## Working example (layman flow)

```mermaid
flowchart LR
  User[User]
  Assistant[Support assistant]
  System[Relevant system]
  User --> Assistant --> System
```

Layman walkthrough of the demo happy path.

## Metadata

| Field | Value |
|-------|--------|
| **Branch** | `cursor/aiphase-N-<summary>` |
| **PR** | # (when merged) |
| **Status** | Planned / In progress / Complete |
| **C2 scenarios** | Scenario numbers from assessment (ai-phases only) |
| **Key paths** | `apps/backend/app/ai/`, etc. |
| **Tests** | Phase-specific checks from [phase-completion SKILL](../../.cursor/skills/phase-completion/SKILL.md) |