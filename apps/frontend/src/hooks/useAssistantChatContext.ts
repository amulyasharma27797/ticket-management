import { useContext } from "react";

import {
  AssistantChatContext,
  type AssistantChatContextValue,
} from "../context/assistantChatContext";

export function useAssistantChatContext(): AssistantChatContextValue {
  const ctx = useContext(AssistantChatContext);
  if (!ctx) {
    throw new Error("useAssistantChatContext must be used within AssistantChatProvider");
  }
  return ctx;
}
