export type AssistantStarterPrompt = {
  label: string;
  message: string;
};

export const ASSISTANT_STARTER_PROMPTS: AssistantStarterPrompt[] = [
  {
    label: "C2 #1 SLA policy",
    message: "What is your ticket resolution or SLA policy?",
  },
  {
    label: "C2 #2 Priority",
    message: "My issue is affecting all users. What priority should I select?",
  },
  {
    label: "C2 #4 Login ticket",
    message: "Create a ticket for an issue with login.",
  },
  {
    label: "C2 #6 Refund follow-up",
    message: "I contacted you yesterday about my refund. Is there any update?",
  },
];