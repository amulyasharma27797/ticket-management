import { useCallback, useEffect, useRef, useState } from "react";

import {
  fetchAssistantConversation,
  fetchAssistantHealth,
  postAssistantChat,
  resetAssistantConversation,
  type AssistantRagScope,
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

function loadStoredConversationId(storageKey: string): string | null {
  try {
    return sessionStorage.getItem(storageKey);
  } catch {
    return null;
  }
}

function persistConversationId(conversationId: string | null, storageKey: string) {
  try {
    if (conversationId) {
      sessionStorage.setItem(storageKey, conversationId);
    } else {
      sessionStorage.removeItem(storageKey);
    }
  } catch {
    // ignore quota errors
  }
}

export type UseAssistantChatOptions = {
  ragScope?: AssistantRagScope;
  conversationStorageKey?: string;
  buildGreeting?: (userName: string) => ChatMessage[];
};

function storedMessagesToChat(
  messages: { id: string; role: "user" | "assistant"; content: string }[],
): ChatMessage[] {
  return messages.map((message) => ({
    id: message.id,
    role: message.role,
    content: message.content,
  }));
}

export function useAssistantChat(userName: string, options: UseAssistantChatOptions = {}) {
  const ragScope = options.ragScope ?? "support";
  const conversationStorageKey =
    options.conversationStorageKey ?? ASSISTANT_CONVERSATION_STORAGE_KEY;
  const buildGreetingRef = useRef(options.buildGreeting);
  buildGreetingRef.current = options.buildGreeting;

  const greetingFor = useCallback((name: string) => {
    const build = buildGreetingRef.current;
    return build ? build(name) : initialAssistantMessages([], name);
  }, []);

  const [messages, setMessages] = useState<ChatMessage[]>(() => {
    const build = buildGreetingRef.current;
    return build ? build(userName) : initialAssistantMessages([], userName);
  });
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
    persistConversationId(data.conversationId, conversationStorageKey);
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
          setMessages(greetingFor(userName));
          setHistoryLoading(false);
        }
        return;
      }

      const storedId = loadStoredConversationId(conversationStorageKey);
      try {
        const data = await fetchAssistantConversation(storedId);
        if (cancelled) return;
        if (storedId && data.conversationId !== storedId) {
          persistConversationId(data.conversationId, conversationStorageKey);
        }
        setConversationId(data.conversationId);
        persistConversationId(data.conversationId, conversationStorageKey);
        setActivePending(data.pendingAction ?? null);
        const restored = storedMessagesToChat(data.messages);
        setMessages(
          restored.length > 0 ? restored : greetingFor(userName),
        );
      } catch (error) {
        if (cancelled) return;
        if (error instanceof ApiError && storedId) {
          persistConversationId(null, conversationStorageKey);
          try {
            const data = await fetchAssistantConversation(null);
            if (cancelled) return;
            setConversationId(data.conversationId);
            persistConversationId(data.conversationId, conversationStorageKey);
            const restored = storedMessagesToChat(data.messages);
            setMessages(
              restored.length > 0 ? restored : greetingFor(userName),
            );
            return;
          } catch {
            // fall through to greeting
          }
        }
        setMessages(greetingFor(userName));
      } finally {
        if (!cancelled) setHistoryLoading(false);
      }
    }

    void hydrateHistory();
    return () => {
      cancelled = true;
    };
  }, [userName, conversationStorageKey, greetingFor]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth", block: "nearest" });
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
          postAssistantChat(trimmed, {
            conversationId: activeConversationId,
            ragScope,
          });

        let data;
        try {
          data = await attemptSend(conversationId);
        } catch (error) {
          if (error instanceof ApiError && error.code === "NOT_FOUND" && conversationId) {
            persistConversationId(null, conversationStorageKey);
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
    [sending, conversationId, memoryReady, applyChatResponse, ragScope, conversationStorageKey],
  );

  const confirmPendingAction = useCallback(
    async (actionId: string) => {
      if (sending || !memoryReady) return;
      setSending(true);
      try {
        const data = await postAssistantChat("", {
          conversationId,
          confirmActionId: actionId,
          ragScope,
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
    [sending, conversationId, memoryReady, applyChatResponse, ragScope],
  );

  const cancelPendingAction = useCallback(async () => {
    if (sending || !memoryReady) return;
    setSending(true);
    try {
      const data = await postAssistantChat("", {
        conversationId,
        cancelPendingAction: true,
        ragScope,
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
  }, [sending, conversationId, memoryReady, applyChatResponse, ragScope]);

  const clearChat = useCallback(async () => {
    const greeting = greetingFor(userName);
    try {
      const data = await resetAssistantConversation();
      setConversationId(data.conversationId);
      persistConversationId(data.conversationId, conversationStorageKey);
    } catch {
      setConversationId(null);
      persistConversationId(null, conversationStorageKey);
    }
    setMessages(greeting);
    setActivePending(null);
  }, [userName, greetingFor, conversationStorageKey]);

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