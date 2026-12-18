export type AssistantChatResponse = {
  reply: string;
  model: string;
  provider: string;
};

export type AssistantHealth = {
  status: string;
  phase: string;
  knowledge_base: {
    configured: boolean;
    path: string;
    document_count: number;
    ready: boolean;
  };
  llm: {
    provider: string;
    model: string;
    configured: boolean;
  };
  chroma: {
    configured: boolean;
    url: string | null;
  };
};

export type ChatMessage = {
  id: string;
  role: "user" | "assistant";
  content: string;
};
