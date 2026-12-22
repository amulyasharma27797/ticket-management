import { apiFetch } from "./client";
import type {
  AssistantChatResponse,
  AssistantConversationResponse,
  AssistantHealth,
  AssistantIngestResponse,
} from "./assistantTypes";

export async function fetchAssistantHealth(): Promise<AssistantHealth> {
  return apiFetch<AssistantHealth>("/assistant/health");
}

export async function postAssistantChat(
  message: string,
  conversationId?: string | null,
): Promise<AssistantChatResponse> {
  return apiFetch<AssistantChatResponse>("/assistant/chat", {
    method: "POST",
    body: JSON.stringify({
      message,
      ...(conversationId ? { conversationId } : {}),
    }),
  });
}

export async function fetchAssistantConversation(
  conversationId?: string | null,
): Promise<AssistantConversationResponse> {
  const query = conversationId ? `?conversationId=${encodeURIComponent(conversationId)}` : "";
  return apiFetch<AssistantConversationResponse>(`/assistant/conversation${query}`);
}

export async function resetAssistantConversation(): Promise<{ conversationId: string }> {
  return apiFetch<{ conversationId: string }>("/assistant/conversation/reset", {
    method: "POST",
    body: JSON.stringify({}),
  });
}

export async function postAssistantIngest(): Promise<AssistantIngestResponse> {
  return apiFetch<AssistantIngestResponse>("/assistant/ingest", {
    method: "POST",
    body: JSON.stringify({}),
  });
}
