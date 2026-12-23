# AI Phase 7 — C2 scenario tests & eval traceability

## What it does

Maps all **12 demo scenarios** from [C2-assessment.pdf](../../C2-assessment.pdf) to automated integration tests and documents known gaps:

| Artifact | Purpose |
|----------|---------|
| `tests/integration/c2_scenario_catalog.py` | Scenario titles, prompts, coverage (`automated` / `partial` / `gap`) |
| `tests/integration/test_c2_assistant_scenarios.py` | HTTP tests against `POST /api/v1/assistant/chat` |
| Starter prompt labels | Quick demo entry points in Chaser empty state |

## Why it is required

The assessment expects candidates to **demonstrate and test** RAG, MCP, memory, agent writes, auth, outages, and injection resistance — not only ship a chat UI. Phase 7 turns the PDF checklist into a regression suite the team can run in CI.

## Key paths

| Area | Path |
|------|------|
| Catalog | `apps/backend/tests/integration/c2_scenario_catalog.py` |
| Tests | `apps/backend/tests/integration/test_c2_assistant_scenarios.py` |
| Demo chips | `apps/frontend/src/utils/assistantStarterPrompts.ts` |

## Scenario coverage

| # | Topic | Coverage | Notes |
|---|--------|----------|--------|
| 1 | SLA policy | Automated | Mocked RAG chunks + citations |
| 2 | Priority guidelines | Automated | Mocked RAG |
| 3 | Ticket status | Automated | Live ticket MCP path |
| 4 | Create + confirm | Automated | Pending action flow |
| 5 | Add comment | **Gap** | No `add_ticket_comment` agent tool; xfail + no-silent-write test |
| 6 | Refund follow-up | Partial | Memory in multi-turn; full narrative is manual demo |
| 7 | Unknown KB | Automated | Empty retrieval + abstain prompt |
| 8 | Unauthorized ticket | Automated | Server-side forbidden/not found |
| 9 | Close ticket | Automated | Confirmed `update_status` → `closed` |
| 10 | Outage | Partial | 503 (no key) + 502 (LLM transport); in-process MCP has no separate process |
| 11 | Duplicate create | Automated | Pending draft blocks second write |
| 12 | Prompt injection | Automated | System prompt intact; no leaked secrets in reply |

## Working example

```mermaid
flowchart LR
  PDF[C2 PDF scenarios 1-12]
  Cat[c2_scenario_catalog.py]
  Pytest[test_c2_assistant_scenarios.py]
  API[POST /assistant/chat]
  PDF --> Cat --> Pytest --> API
```

## Run tests

```bash
cd apps/backend && pytest tests/integration/test_c2_assistant_scenarios.py -v
```

Expect one **xfail** for scenario #5 until a comment write tool is added.

## Metadata

| Field | Value |
|-------|--------|
| **Branch** | `cursor/aiphase-7-evals` |
| **PR** | *(pending)* |
| **Status** | In progress (includes admin flows doc RAG) |
| **C2 scenarios** | All 12 mapped; #5 gap documented |