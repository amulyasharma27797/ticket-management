export type CitationOrigin = "rag" | "mcp";

export type AssistantCitation = {
  source: string;
  excerpt: string;
  origin?: CitationOrigin;
};

export type AssistantIngestCorpusStats = {
  documents: number;
  chunks: number;
  corpus?: string;
};

export type AssistantIngestResponse = {
  documents: number;
  chunks: number;
  support?: AssistantIngestCorpusStats;
  internal?: AssistantIngestCorpusStats & { ingested?: boolean; error?: string };
};

export type PendingCreateTicket = {
  actionId: string;
  kind: "create_ticket";
  title: string;
  description: string;
  priority: string;
  assigneeId: string;
  assigneeName: string;
};

export type PendingUpdateStatus = {
  actionId: string;
  kind: "update_status";
  ticketId: string;
  ticketDisplayId: string;
  ticketTitle: string;
  currentStatus: string;
  newStatus: string;
};

export type PendingUpdateDescription = {
  actionId: string;
  kind: "update_description";
  ticketId: string;
  ticketDisplayId: string;
  ticketTitle: string;
  newDescription: string;
};

export type PendingAssignTicket = {
  actionId: string;
  kind: "assign_ticket";
  ticketId: string;
  ticketDisplayId: string;
  ticketTitle: string;
  assigneeId: string;
  assigneeName: string;
};

export type AssistantPendingAction =
  | PendingCreateTicket
  | PendingUpdateStatus
  | PendingUpdateDescription
  | PendingAssignTicket;

export type AssistantChatResponse = {
  reply: string;
  model: string;
  provider: string;
  citations: AssistantCitation[];
  tool_status?: string[];
  conversationId: string;
  pendingAction?: AssistantPendingAction | null;
  route?: string | null;
};

export type AssistantStoredMessage = {
  id: string;
  role: "user" | "assistant";
  content: string;
  createdAt: string;
};

export type AssistantConversationResponse = {
  conversationId: string;
  messages: AssistantStoredMessage[];
  pendingAction?: AssistantPendingAction | null;
};

export type AssistantHealth = {
  status: string;
  phase: string;
  memory?: {
    schemaReady?: boolean;
    summarize_over?: number;
    summarizeOver?: number;
    keep_recent?: number;
    keepRecent?: number;
  };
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
    internal?: {
      collection: string;
      chunk_count: number;
      ready: boolean;
      documents_path?: string;
      source_document_count?: number;
      source_ready?: boolean;
    };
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
  pendingAction?: AssistantPendingAction | null;
};
