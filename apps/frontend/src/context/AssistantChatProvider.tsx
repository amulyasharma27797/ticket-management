import { useMemo, useState, type ReactNode } from "react";

import { useAssistantChat } from "../hooks/useAssistantChat";
import { useAuth } from "../hooks/useAuth";
import {
  AssistantChatContext,
  type AssistantPopupAnchor,
} from "./assistantChatContext";

export function AssistantChatProvider({ children }: { children: ReactNode }) {
  const { user } = useAuth();
  const chat = useAssistantChat(user.name);
  const [isOpen, setIsOpen] = useState(false);
  const [popupAnchor, setPopupAnchor] = useState<AssistantPopupAnchor>("viewport");

  const value = useMemo(
    () => ({
      ...chat,
      isOpen,
      popupAnchor,
      open: (anchor: AssistantPopupAnchor = "viewport") => {
        setPopupAnchor(anchor);
        setIsOpen(true);
      },
      close: () => setIsOpen(false),
      toggle: (anchor: AssistantPopupAnchor = "viewport") => {
        setPopupAnchor(anchor);
        setIsOpen((prev) => !prev);
      },
    }),
    [chat, isOpen, popupAnchor],
  );

  return <AssistantChatContext.Provider value={value}>{children}</AssistantChatContext.Provider>;
}
