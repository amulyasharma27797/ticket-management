import { apiFetch } from "./client";
import type {
  AssistantChatResponse,
  AssistantHealth,
  AssistantIngestResponse,
} from "./assistantTypes";

export async function fetchAssistantHealth(): Promise<AssistantHealth> {
  return apiFetch<AssistantHealth>("/assistant/health");
}

export async function postAssistantChat(message: string): Promise<AssistantChatResponse> {
  return apiFetch<AssistantChatResponse>("/assistant/chat", {
    method: "POST",
    body: JSON.stringify({ message }),
  });
}

export async function postAssistantIngest(): Promise<AssistantIngestResponse> {
  return apiFetch<AssistantIngestResponse>("/assistant/ingest", {
    method: "POST",
    body: JSON.stringify({}),
  });
}
