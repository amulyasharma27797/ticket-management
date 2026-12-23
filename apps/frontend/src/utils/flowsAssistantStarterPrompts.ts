import type { AssistantStarterPrompt } from "./assistantStarterPrompts";

export const FLOWS_DOC_STARTER_PROMPTS: AssistantStarterPrompt[] = [
  {
    label: "Phase 5 agent",
    message: "What does AI Phase 5 deliver for the Chaser agent?",
  },
  {
    label: "RAG vs MCP",
    message: "When should Chaser use RAG versus MCP ticket tools?",
  },
  {
    label: "C2 scenarios",
    message: "What are the Phase 7 C2 scenario tests and known gaps?",
  },
  {
    label: "Confirmed writes",
    message: "How does confirm-before-write work in the agent graph?",
  },
];