import { apiFetch } from "./client";
import type { AssistantChatResponse, AssistantHealth } from "./assistantTypes";

export async function fetchAssistantHealth(): Promise<AssistantHealth> {
  return apiFetch<AssistantHealth>("/assistant/health");
}

export async function postAssistantChat(message: string): Promise<AssistantChatResponse> {
  return apiFetch<AssistantChatResponse>("/assistant/chat", {
    method: "POST",
    body: JSON.stringify({ message }),
  });
}
