import { createContext } from "react";

import type { AssistantChatState } from "../hooks/useAssistantChat";

export type AssistantPopupAnchor = "sidebar" | "viewport";

export type AssistantChatContextValue = AssistantChatState & {
  isOpen: boolean;
  popupAnchor: AssistantPopupAnchor;
  open: (anchor?: AssistantPopupAnchor) => void;
  close: () => void;
  toggle: (anchor?: AssistantPopupAnchor) => void;
};

export const AssistantChatContext = createContext<AssistantChatContextValue | null>(null);
