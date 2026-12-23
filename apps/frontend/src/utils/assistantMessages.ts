import { ApiError } from "../api/client";
import type { ChatMessage } from "../api/assistantTypes";

export const ASSISTANT_DISPLAY_NAME = "Chaser";

/** @deprecated Server-side memory (AI Phase 4); kept for one-time migration reads only. */
export const ASSISTANT_MESSAGES_STORAGE_KEY = "ticketflow-assistant-messages";

export const ASSISTANT_CONVERSATION_STORAGE_KEY = "ticketflow-assistant-conversation-id";

export const ASSISTANT_FLOWS_CONVERSATION_STORAGE_KEY =
  "ticketflow-assistant-flows-doc-conversation-id";

export const CHASER_GREETING_ID = "chaser-session-greeting";

/** Shown when the model is not wired up yet (health banner). */
export const ASSISTANT_WARMING_UP_HINT =
  "I'm still getting wired up to answer properly — say hello anyway and I'll do my best.";

export function buildChaserGreetingMessage(userName: string): ChatMessage {
  const trimmed = userName.trim();
  const firstName = trimmed ? trimmed.split(/\s+/)[0] : "there";
  return {
    id: CHASER_GREETING_ID,
    role: "assistant",
    content: `Hey ${firstName}, I'm ${ASSISTANT_DISPLAY_NAME} — your support sidekick. Ask about **policies**, **ticket status**, or say **create a ticket** (I'll ask you to confirm before anything is saved).`,
  };
}

export function initialAssistantMessages(
  stored: ChatMessage[],
  userName: string,
): ChatMessage[] {
  if (stored.length > 0) {
    return normalizeChatMessages(stored);
  }
  return [buildChaserGreetingMessage(userName)];
}

/** Read legacy sessionStorage thread once, then drop it. */
export function consumeLegacyStoredMessages(): ChatMessage[] {
  try {
    const raw = sessionStorage.getItem(ASSISTANT_MESSAGES_STORAGE_KEY);
    if (!raw) return [];
    sessionStorage.removeItem(ASSISTANT_MESSAGES_STORAGE_KEY);
    const parsed = JSON.parse(raw) as ChatMessage[];
    return Array.isArray(parsed) ? normalizeChatMessages(parsed) : [];
  } catch {
    return [];
  }
}

const REPLIES_BY_CODE: Record<string, string> = {
  SERVICE_UNAVAILABLE:
    "I'm still trying to get you answers — my brain isn't plugged in yet. Hang tight!",
  LLM_ERROR:
    "I tripped on the way to the answer server. Mind asking again in a moment?",
  UNAUTHORIZED: "You'll need to sign in again before I can chat with you.",
};

export function getAssistantErrorReply(error: unknown): string {
  if (error instanceof ApiError && REPLIES_BY_CODE[error.code]) {
    return REPLIES_BY_CODE[error.code];
  }
  const code =
    error instanceof ApiError
      ? error.code
      : error && typeof error === "object" && "code" in error
        ? String((error as { code: unknown }).code)
        : null;
  if (code && REPLIES_BY_CODE[code]) {
    return REPLIES_BY_CODE[code];
  }
  return "Something got tangled on my end — try that again?";
}

/** If the user sent again before we replied, bridge with an assistant line so the thread alternates. */
export const ASSISTANT_UNANSWERED_BRIDGE =
  "Still working on your last note — here's the next thing you sent.";

export function isGreetingOnlyThread(messages: ChatMessage[]): boolean {
  return messages.length === 1 && messages[0]?.id === CHASER_GREETING_ID;
}

export function appendUserTurn(messages: ChatMessage[], userMessage: ChatMessage): ChatMessage[] {
  const next = [...messages];
  if (next.length > 0 && next[next.length - 1]?.role === "user") {
    next.push({
      id: crypto.randomUUID(),
      role: "assistant",
      content: ASSISTANT_UNANSWERED_BRIDGE,
    });
  }
  next.push(userMessage);
  return next;
}

/** Collapse legacy sessions that had back-to-back user bubbles. */
export function normalizeChatMessages(messages: ChatMessage[]): ChatMessage[] {
  const normalized: ChatMessage[] = [];
  for (const message of messages) {
    const last = normalized[normalized.length - 1];
    if (message.role === "user" && last?.role === "user") {
      normalized.push({
        id: crypto.randomUUID(),
        role: "assistant",
        content: ASSISTANT_UNANSWERED_BRIDGE,
      });
    }
    normalized.push(message);
  }
  return normalized;
}
