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

export type AssistantRagScope = "support" | "internal";

export type AssistantChatOptions = {
  conversationId?: string | null;
  confirmActionId?: string | null;
  cancelPendingAction?: boolean;
  ragScope?: AssistantRagScope;
};

export async function postAssistantChat(
  message: string,
  options: AssistantChatOptions = {},
): Promise<AssistantChatResponse> {
  return apiFetch<AssistantChatResponse>("/assistant/chat", {
    method: "POST",
    body: JSON.stringify({
      message,
      ...(options.conversationId ? { conversationId: options.conversationId } : {}),
      ...(options.confirmActionId ? { confirmActionId: options.confirmActionId } : {}),
      ...(options.cancelPendingAction ? { cancelPendingAction: true } : {}),
      ...(options.ragScope && options.ragScope !== "support"
        ? { ragScope: options.ragScope }
        : {}),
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

export async function postAssistantInternalIngest(): Promise<AssistantIngestResponse> {
  return apiFetch<AssistantIngestResponse>("/assistant/ingest/internal", {
    method: "POST",
    body: JSON.stringify({}),
  });
}
