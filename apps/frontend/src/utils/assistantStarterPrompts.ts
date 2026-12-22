export type AssistantStarterPrompt = {
  label: string;
  message: string;
};

export const ASSISTANT_STARTER_PROMPTS: AssistantStarterPrompt[] = [
  {
    label: "Critical SLA",
    message: "What is the response target for critical priority tickets?",
  },
  {
    label: "Create a ticket",
    message: "Create a ticket: Brief title and what the user is experiencing.",
  },
  {
    label: "Ticket status",
    message: "What is the status of my most recent ticket?",
  },
  {
    label: "Escalation help",
    message: "How do I escalate an urgent issue?",
  },
];