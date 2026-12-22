import { useCallback, useEffect, useRef, useState } from "react";

import {
  fetchAssistantConversation,
  fetchAssistantHealth,
  postAssistantChat,
  resetAssistantConversation,
} from "../api/assistant";
import { ApiError } from "../api/client";
import type { AssistantPendingAction, ChatMessage } from "../api/assistantTypes";
import type { AssistantChatResponse } from "../api/assistantTypes";
import {
  appendUserTurn,
  ASSISTANT_CONVERSATION_STORAGE_KEY,
  buildChaserGreetingMessage,
  getAssistantErrorReply,
  initialAssistantMessages,
} from "../utils/assistantMessages";
import { notifyTicketListChanged } from "../utils/ticketListRefresh";

function newMessageId(): string {
  return crypto.randomUUID();
}

function loadStoredConversationId(): string | null {
  try {
    return sessionStorage.getItem(ASSISTANT_CONVERSATION_STORAGE_KEY);
  } catch {
    return null;
  }
}

function persistConversationId(conversationId: string | null) {
  try {
    if (conversationId) {
      sessionStorage.setItem(ASSISTANT_CONVERSATION_STORAGE_KEY, conversationId);
    } else {
      sessionStorage.removeItem(ASSISTANT_CONVERSATION_STORAGE_KEY);
    }
  } catch {
    // ignore quota errors
  }
}

function storedMessagesToChat(
  messages: { id: string; role: "user" | "assistant"; content: string }[],
): ChatMessage[] {
  return messages.map((message) => ({
    id: message.id,
    role: message.role,
    content: message.content,
  }));
}

export function useAssistantChat(userName: string) {
  const [messages, setMessages] = useState<ChatMessage[]>(() =>
    initialAssistantMessages([], userName),
  );
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [historyLoading, setHistoryLoading] = useState(true);
  const [draft, setDraft] = useState("");
  const [sending, setSending] = useState(false);
  const [llmReady, setLlmReady] = useState<boolean | null>(null);
  const [memoryReady, setMemoryReady] = useState(true);
  const [activePending, setActivePending] = useState<AssistantPendingAction | null>(null);
  const bottomRef = useRef<HTMLDivElement | null>(null);

  const applyChatResponse = useCallback((data: AssistantChatResponse, userText?: string) => {
    setConversationId(data.conversationId);
    persistConversationId(data.conversationId);
    setActivePending(data.pendingAction ?? null);
    if (userText?.trim()) {
      const userMessage: ChatMessage = {
        id: newMessageId(),
        role: "user",
        content: userText.trim(),
      };
      setMessages((prev) => appendUserTurn(prev, userMessage));
    }
    setMessages((prev) => [
      ...prev,
      {
        id: newMessageId(),
        role: "assistant",
        content: data.reply,
        citations: data.citations?.length ? data.citations : undefined,
        toolStatus: data.tool_status?.length ? data.tool_status : undefined,
        pendingAction: data.pendingAction ?? undefined,
      },
    ]);
  }, []);

  useEffect(() => {
    let cancelled = false;

    async function hydrateHistory() {
      setHistoryLoading(true);
      let schemaReady = true;
      try {
        const health = await fetchAssistantHealth();
        schemaReady = health.memory?.schemaReady !== false;
        if (!cancelled) {
          setLlmReady(health.llm.configured);
          setMemoryReady(schemaReady);
        }
      } catch {
        if (!cancelled) setLlmReady(null);
      }

      if (!schemaReady) {
        if (!cancelled) {
          setMessages([buildChaserGreetingMessage(userName)]);
          setHistoryLoading(false);
        }
        return;
      }

      const storedId = loadStoredConversationId();
      try {
        const data = await fetchAssistantConversation(storedId);
        if (cancelled) return;
        if (storedId && data.conversationId !== storedId) {
          persistConversationId(data.conversationId);
        }
        setConversationId(data.conversationId);
        persistConversationId(data.conversationId);
        setActivePending(data.pendingAction ?? null);
        const restored = storedMessagesToChat(data.messages);
        setMessages(
          restored.length > 0 ? restored : [buildChaserGreetingMessage(userName)],
        );
      } catch (error) {
        if (cancelled) return;
        if (error instanceof ApiError && storedId) {
          persistConversationId(null);
          try {
            const data = await fetchAssistantConversation(null);
            if (cancelled) return;
            setConversationId(data.conversationId);
            persistConversationId(data.conversationId);
            const restored = storedMessagesToChat(data.messages);
            setMessages(
              restored.length > 0 ? restored : [buildChaserGreetingMessage(userName)],
            );
            return;
          } catch {
            // fall through to greeting
          }
        }
        setMessages([buildChaserGreetingMessage(userName)]);
      } finally {
        if (!cancelled) setHistoryLoading(false);
      }
    }

    void hydrateHistory();
    return () => {
      cancelled = true;
    };
  }, [userName]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, sending, activePending]);

  const sendMessage = useCallback(
    async (text: string) => {
      const trimmed = text.trim();
      if (!trimmed || sending || !memoryReady) return;

      const userMessage: ChatMessage = {
        id: newMessageId(),
        role: "user",
        content: trimmed,
      };
      setMessages((prev) => appendUserTurn(prev, userMessage));
      setDraft("");
      setSending(true);

      try {
        const attemptSend = async (activeConversationId: string | null) =>
          postAssistantChat(trimmed, { conversationId: activeConversationId });

        let data;
        try {
          data = await attemptSend(conversationId);
        } catch (error) {
          if (error instanceof ApiError && error.code === "NOT_FOUND" && conversationId) {
            persistConversationId(null);
            setConversationId(null);
            data = await attemptSend(null);
          } else {
            throw error;
          }
        }
        applyChatResponse(data);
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
    },
    [sending, conversationId, memoryReady, applyChatResponse],
  );

  const confirmPendingAction = useCallback(
    async (actionId: string) => {
      if (sending || !memoryReady) return;
      setSending(true);
      try {
        const data = await postAssistantChat("", {
          conversationId,
          confirmActionId: actionId,
        });
        applyChatResponse(data);
        notifyTicketListChanged();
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
    },
    [sending, conversationId, memoryReady, applyChatResponse],
  );

  const cancelPendingAction = useCallback(async () => {
    if (sending || !memoryReady) return;
    setSending(true);
    try {
      const data = await postAssistantChat("", {
        conversationId,
        cancelPendingAction: true,
      });
      applyChatResponse(data);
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
  }, [sending, conversationId, memoryReady, applyChatResponse]);

  const clearChat = useCallback(async () => {
    const greeting = buildChaserGreetingMessage(userName);
    try {
      const data = await resetAssistantConversation();
      setConversationId(data.conversationId);
      persistConversationId(data.conversationId);
    } catch {
      setConversationId(null);
      persistConversationId(null);
    }
    setMessages([greeting]);
    setActivePending(null);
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
    historyLoading,
    memoryReady,
    llmReady,
    bottomRef,
    sendMessage,
    clearChat,
    appendAssistantNotice,
    activePending,
    confirmPendingAction,
    cancelPendingAction,
  };
}

export type AssistantChatState = ReturnType<typeof useAssistantChat>;