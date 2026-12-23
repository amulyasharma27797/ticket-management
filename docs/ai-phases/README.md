# C2 AI assistant phases (0–7)

Delivery track for the [C2 assessment](../../C2-assessment.pdf): LLM, RAG (synthetic KB), MCP (live tickets), memory, agent, UI, and scenario tests.

| AI Phase | Doc | Branch | Status |
|----------|-----|--------|--------|
| 0 | [ai-phase-0.md](ai-phase-0.md) | `cursor/aiphase-0-ai-scaffold` | Complete ([#13](https://github.com/amulyasharma27797/ticket-management/pull/13), [#14](https://github.com/amulyasharma27797/ticket-management/pull/14), [#15](https://github.com/amulyasharma27797/ticket-management/pull/15)) |
| 1 | [ai-phase-1.md](ai-phase-1.md) | `cursor/aiphase-1-llm` | Complete ([#17](https://github.com/amulyasharma27797/ticket-management/pull/17)) |
| 2 | [ai-phase-2.md](ai-phase-2.md) | `cursor/aiphase-2-rag` | Complete ([#18](https://github.com/amulyasharma27797/ticket-management/pull/18)) |
| 3 | [ai-phase-3.md](ai-phase-3.md) | `cursor/aiphase-3-mcp` | Complete ([#19](https://github.com/amulyasharma27797/ticket-management/pull/19)) |
| 4 | [ai-phase-4.md](ai-phase-4.md) | `cursor/aiphase-4-memory` | Complete ([#20](https://github.com/amulyasharma27797/ticket-management/pull/20)) |
| 5 | [ai-phase-5.md](ai-phase-5.md) | `cursor/aiphase-5-agent` | Complete ([#21](https://github.com/amulyasharma27797/ticket-management/pull/21)) |
| 6 | [ai-phase-6.md](ai-phase-6.md) | `cursor/aiphase-6-assistant-ui` | Complete ([#22](https://github.com/amulyasharma27797/ticket-management/pull/22)) |
| 7 | [ai-phase-7.md](ai-phase-7.md) | `cursor/aiphase-7-evals` | In progress — 12 C2 scenario tests (`test_c2_assistant_scenarios.py`; #5 xfail until comment tool) |

Each shipped phase adds or updates `ai-phase-N.md` from [_template.md](_template.md) before merge. **UI ships incrementally** with each phase — see [incremental-ui.md](incremental-ui.md). Roadmap table: [README](../../README.md#c2-ai-assistant-roadmap-ai-phases).

**Phase 7 verify (with stack up):** `docker compose exec backend python -m pytest tests/integration/test_c2_assistant_scenarios.py -v`