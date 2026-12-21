import { useCallback, useEffect, useRef, useState } from "react";

import { fetchAssistantHealth, postAssistantChat } from "../api/assistant";
import type { ChatMessage } from "../api/assistantTypes";
import {
  appendUserTurn,
  ASSISTANT_MESSAGES_STORAGE_KEY,
  buildChaserGreetingMessage,
  getAssistantErrorReply,
  initialAssistantMessages,
} from "../utils/assistantMessages";

function newMessageId(): string {
  return crypto.randomUUID();
}

function loadStoredMessages(): ChatMessage[] {
  try {
    const raw = sessionStorage.getItem(ASSISTANT_MESSAGES_STORAGE_KEY);
    if (!raw) return [];
    const parsed = JSON.parse(raw) as ChatMessage[];
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

function persistMessages(messages: ChatMessage[]) {
  try {
    sessionStorage.setItem(ASSISTANT_MESSAGES_STORAGE_KEY, JSON.stringify(messages));
  } catch {
    // ignore quota errors
  }
}

export function useAssistantChat(userName: string) {
  const [messages, setMessages] = useState<ChatMessage[]>(() =>
    initialAssistantMessages(loadStoredMessages(), userName),
  );
  const [draft, setDraft] = useState("");
  const [sending, setSending] = useState(false);
  const [llmReady, setLlmReady] = useState<boolean | null>(null);
  const bottomRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    persistMessages(messages);
  }, [messages]);

  useEffect(() => {
    fetchAssistantHealth()
      .then((health) => setLlmReady(health.llm.configured))
      .catch(() => setLlmReady(null));
  }, []);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, sending]);

  const sendMessage = useCallback(async (text: string) => {
    const trimmed = text.trim();
    if (!trimmed || sending) return;

    const userMessage: ChatMessage = {
      id: newMessageId(),
      role: "user",
      content: trimmed,
    };
    setMessages((prev) => appendUserTurn(prev, userMessage));
    setDraft("");
    setSending(true);

    try {
      const data = await postAssistantChat(trimmed);
      setMessages((prev) => [
        ...prev,
        {
          id: newMessageId(),
          role: "assistant",
          content: data.reply,
          citations: data.citations?.length ? data.citations : undefined,
          toolStatus: data.tool_status?.length ? data.tool_status : undefined,
        },
      ]);
    } catch (error) {
      setMessages((prev) => [
        ...prev,
        {
          id: newMessageId(),
          role: "assistant",
          content: getAssistantErrorReply(error),
        },
      ]);
    } finally {
      setSending(false);
    }
  }, [sending]);

  const clearChat = useCallback(() => {
    const greeting = buildChaserGreetingMessage(userName);
    setMessages([greeting]);
    persistMessages([greeting]);
  }, [userName]);

  const appendAssistantNotice = useCallback((content: string) => {
    const trimmed = content.trim();
    if (!trimmed) return;
    setMessages((prev) => [
      ...prev,
      { id: newMessageId(), role: "assistant", content: trimmed },
    ]);
  }, []);

  return {
    messages,
    draft,
    setDraft,
    sending,
    llmReady,
    bottomRef,
    sendMessage,
    clearChat,
    appendAssistantNotice,
  };
}

export type AssistantChatState = ReturnType<typeof useAssistantChat>;
