export type CitationOrigin = "rag" | "mcp";

export type AssistantCitation = {
  source: string;
  excerpt: string;
  origin?: CitationOrigin;
};

export type AssistantIngestResponse = {
  documents: number;
  chunks: number;
};

export type AssistantChatResponse = {
  reply: string;
  model: string;
  provider: string;
  citations: AssistantCitation[];
  tool_status?: string[];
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
  rag: {
    configured: boolean;
    collection: string;
    chunk_count: number;
    top_k: number;
    ready: boolean;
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
  citations?: AssistantCitation[];
  toolStatus?: string[];
};
