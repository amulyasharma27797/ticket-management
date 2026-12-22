# C2 AI assistant phases (0–7)

Delivery track for the [C2 assessment](../../C2-assessment.pdf): LLM, RAG (synthetic KB), MCP (live tickets), memory, agent, UI, and scenario tests.

| AI Phase | Doc | Branch | Status |
|----------|-----|--------|--------|
| 0 | [ai-phase-0.md](ai-phase-0.md) | `cursor/aiphase-0-ai-scaffold` | Complete |
| 1 | [ai-phase-1.md](ai-phase-1.md) | `cursor/aiphase-1-llm` | Complete |
| 2 | [ai-phase-2.md](ai-phase-2.md) | `cursor/aiphase-2-rag` | Complete ([#18](https://github.com/amulyasharma27797/ticket-management/pull/18)) |
| 3 | **Complete** | `cursor/aiphase-3-mcp` | In-process MCP ticket lookup — [ai-phase-3.md](ai-phase-3.md) |
| 4 | **Complete** | `cursor/aiphase-4-memory` | Server memory + summarization — [ai-phase-4.md](ai-phase-4.md) |
| 5 | **Complete** | `cursor/aiphase-5-agent` | LangGraph agent + confirmed writes — [ai-phase-5.md](ai-phase-5.md) |
| 6 | **Complete** | `cursor/aiphase-6-assistant-ui` | Assistant UX polish — [ai-phase-6.md](ai-phase-6.md) |
| 7 | *(not written yet)* | `cursor/aiphase-7-evals` | Planned |

Each shipped phase adds or updates `ai-phase-N.md` from [_template.md](_template.md) before merge. **UI ships incrementally** with each phase — see [incremental-ui.md](incremental-ui.md). Roadmap table: [README](../../README.md#c2-ai-assistant-roadmap-ai-phases).
