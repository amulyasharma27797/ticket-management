export type FlowMode = "layman" | "code";
export type FlowExampleId = "rag" | "mcp" | "greeting";
export type FlowLayer = "ui" | "api" | "service" | "rag" | "mcp" | "llm" | "response";

export type FlowStep = {
  title: string;
  body: string;
  layer: FlowLayer;
  emoji: string;
  method?: string;
  file?: string;
  handsOff?: string;
  code?: string;
};

export type FlowExample = {
  id: FlowExampleId;
  title: string;
  tagline: string;
  userMessage: string;
  outcome: string;
  layman: FlowStep[];
  code: FlowStep[];
};

const LAYER_LABELS: Record<FlowLayer, string> = {
  ui: "Browser UI",
  api: "HTTP API",
  service: "Chat service",
  rag: "RAG / Chroma",
  mcp: "MCP tools",
  llm: "LLM provider",
  response: "Back to UI",
};

export function layerLabel(layer: FlowLayer): string {
  return LAYER_LABELS[layer];
}

export const LAYER_COLORS: Record<FlowLayer, string> = {
  ui: "from-violet-500 to-fuchsia-500",
  api: "from-sky-500 to-cyan-500",
  service: "from-indigo-500 to-blue-600",
  rag: "from-amber-500 to-orange-500",
  mcp: "from-emerald-500 to-teal-500",
  llm: "from-rose-500 to-pink-500",
  response: "from-slate-600 to-slate-800",
};

export const FLOW_EXAMPLES: FlowExample[] = [
  {
    id: "rag",
    title: "Policy question",
    tagline: "RAG lights up",
    userMessage: "What is our P1 response target?",
    outcome: "Grounded answer + Sources from the knowledge pack.",
    layman: [
      {
        layer: "ui",
        emoji: "💬",
        title: "You send a question",
        body: "Chaser popup or /assistant — same thread, your JWT proves who you are.",
      },
      {
        layer: "api",
        emoji: "🛡️",
        title: "Server checks auth",
        body: "Only signed-in users hit the assistant API; admins can sync the KB separately.",
      },
      {
        layer: "rag",
        emoji: "📚",
        title: "Help articles are searched",
        body: "Your words become a vector search over synthetic markdown — never live tickets.",
      },
      {
        layer: "rag",
        emoji: "🎯",
        title: "Only strong matches count",
        body: "Weak matches are dropped so casual greetings do not sprout random Sources.",
      },
      {
        layer: "llm",
        emoji: "✨",
        title: "Chaser composes an answer",
        body: "The model reads internal excerpts but speaks in plain support language — no filenames.",
      },
      {
        layer: "response",
        emoji: "📎",
        title: "Sources appear on demand",
        body: "Tap Sources under the bubble to see which articles backed the reply.",
      },
    ],
    code: [
      {
        layer: "ui",
        emoji: "⌨️",
        title: "Submit message",
        file: "hooks/useAssistantChat.ts",
        method: "sendMessage(text)",
        body: "Validates draft, appends user bubble, calls the API hook.",
        handsOff: "trimmed string → postAssistantChat()",
        code: 'await postAssistantChat(trimmed)\n→ POST /api/v1/assistant/chat',
      },
      {
        layer: "api",
        emoji: "🌐",
        title: "FastAPI route",
        file: "app/ai/router.py",
        method: "assistant_chat(payload, current_user, chat_service)",
        body: "JWT → User model; body validated as AssistantChatRequest.",
        handsOff: "current_user, payload.message → ChatService.chat()",
        code: "Depends(get_current_user)\nDepends(get_chat_service)",
      },
      {
        layer: "service",
        emoji: "🧠",
        title: "Orchestration entry",
        file: "app/ai/chat_service.py",
        method: "ChatService.chat(user, message)",
        body: "Ensures LLM_API_KEY; decides whether RAG is ready.",
        handsOff: "message → retrieve_context(message) when rag.ready",
        code: 'rag_ready = rag_status()["ready"]\nretrieved = retrieve_context(message) if rag_ready else []',
      },
      {
        layer: "rag",
        emoji: "🧬",
        title: "Embed query",
        file: "app/ai/rag/retrieve.py",
        method: "embed_texts([query])",
        body: "Gemini/OpenAI embedding model turns the user message into a vector.",
        handsOff: "vector → query_chunks(embedding, top_k)",
        code: "app/ai/embeddings.py → embed_texts()",
      },
      {
        layer: "rag",
        emoji: "🗄️",
        title: "Chroma query + filter",
        file: "app/ai/rag/retrieve.py",
        method: "retrieve_context() → query_chunks()",
        body: "Fetches top-k chunks; keeps only distances ≤ max_distance_for_query().",
        handsOff: "list[RetrievedChunk] → format_context_block()",
        code: "store.query_chunks()\nrelevance.max_distance_for_query()\n→ RetrievedChunk(source, text, distance)",
      },
      {
        layer: "service",
        emoji: "📝",
        title: "Build prompts",
        file: "app/ai/prompts.py",
        method: "build_system_prompt(context_block)",
        body: "Injects internal excerpts; instructs model not to name files in the reply.",
        handsOff: "messages[] → LLM client",
        code: '[{"role":"system","content":...}, {"role":"user","content":message}]',
      },
      {
        layer: "llm",
        emoji: "🤖",
        title: "Model completion",
        file: "app/ai/llm.py",
        method: "build_llm_client().complete(messages)",
        body: "Gemini or OpenAI returns assistant prose.",
        handsOff: "reply string → citation mapping",
        code: "client.complete(messages) → str",
      },
      {
        layer: "service",
        emoji: "🏷️",
        title: "Attach citations",
        file: "app/ai/rag/citations.py",
        method: "to_assistant_citation(chunk, origin='rag')",
        body: "Only chunks that survived retrieval; excerpt is a full sentence line.",
        handsOff: "AssistantChatData → success_response()",
        code: "AssistantChatData(reply, model, provider, citations)",
      },
      {
        layer: "api",
        emoji: "📦",
        title: "JSON envelope",
        file: "app/core/responses.py",
        method: "success_response(result.model_dump())",
        body: "Standard { success, data } shape for the frontend.",
        handsOff: "JSON → fetch handler",
      },
      {
        layer: "response",
        emoji: "🖥️",
        title: "Render in chat",
        file: "AssistantChatPanel.tsx",
        method: "setMessages + AssistantMessageSources",
        body: "Markdown reply; collapsible Sources if citations.length > 0.",
        handsOff: "User reads answer — journey complete 🎉",
      },
    ],
  },
  {
    id: "mcp",
    title: "Live ticket",
    tagline: "MCP lane",
    userMessage: "What is the status of ticket TCK-1001?",
    outcome: "Answer from PostgreSQL + tool status line (when Phase 3 ships).",
    layman: [
      {
        layer: "ui",
        emoji: "🎫",
        title: "You ask about a real ticket",
        body: "Chaser cannot guess ticket state from articles — it must look up the app.",
      },
      {
        layer: "mcp",
        emoji: "🔧",
        title: "A ticket tool runs",
        body: "Same permissions as the ticket pages: requesters cannot peek at others’ tickets.",
      },
      {
        layer: "mcp",
        emoji: "✅",
        title: "Tool status in chat",
        body: "You see a short line like “Looked up TCK-1001” or “Not allowed”.",
      },
      {
        layer: "llm",
        emoji: "💡",
        title: "Chaser explains the result",
        body: "Natural language summary — no raw JSON dumped on you.",
      },
      {
        layer: "response",
        emoji: "📎",
        title: "MCP Sources",
        body: "Optional citation with origin mcp (ticket id + summary).",
      },
    ],
    code: [
      {
        layer: "ui",
        emoji: "⌨️",
        title: "Same chat entry",
        file: "hooks/useAssistantChat.ts",
        method: "postAssistantChat(message)",
        body: "Identical transport as RAG; routing happens server-side.",
        handsOff: "POST /assistant/chat",
      },
      {
        layer: "api",
        emoji: "🌐",
        title: "Route",
        file: "app/ai/router.py",
        method: "assistant_chat(...)",
        handsOff: "ChatService.chat(user, message)",
        body: "User JWT carries role for tool authorization.",
      },
      {
        layer: "service",
        emoji: "🔀",
        title: "Ticket tool dispatch",
        file: "app/ai/chat_service.py",
        method: "run_ticket_lookups(ticket_service, user, message)",
        body: "Parses TCK-#### or ticket UUID in the message; runs in-process tools before RAG.",
        handsOff: "TicketToolResult[] → format_ticket_tool_context()",
        code: "app/ai/mcp/tools.py\n→ TicketService.get_ticket()",
      },
      {
        layer: "mcp",
        emoji: "🗃️",
        title: "Ticket service",
        file: "app/services/ticket_service.py",
        method: "get_ticket(current_user, ticket_id)",
        body: "Forbidden → safe error; found → structured fields (status, priority, title).",
        handsOff: "tool result dict → LLM messages",
      },
      {
        layer: "llm",
        emoji: "🤖",
        title: "Summarize for human",
        file: "app/ai/llm.py",
        method: "complete(messages with tool output)",
        body: "Never invent ticket ids or statuses not present in tool JSON.",
        handsOff: "reply + tool_status + mcp citations",
      },
      {
        layer: "response",
        emoji: "🖥️",
        title: "UI tool line",
        file: "AssistantChatPanel.tsx",
        method: "render tool_status + Sources",
        body: "AssistantToolStatus shows lines from API tool_status under the bubble.",
        handsOff: "Done — no debugger required",
      },
    ],
  },
  {
    id: "greeting",
    title: "Small talk",
    tagline: "No Sources",
    userMessage: "hi",
    outcome: "Friendly reply; citations stay empty.",
    layman: [
      {
        layer: "ui",
        emoji: "👋",
        title: "Quick hello",
        body: "No policy intent — Chaser stays conversational.",
      },
      {
        layer: "rag",
        emoji: "🚫",
        title: "Retrieval finds nothing useful",
        body: "Vectors may return chunks but distances fail the relevance gate.",
      },
      {
        layer: "llm",
        emoji: "😊",
        title: "General reply",
        body: "No SLA numbers or ticket facts are invented.",
      },
      {
        layer: "response",
        emoji: "✨",
        title: "Clean bubble",
        body: "No Sources button — citations: [] in the API.",
      },
    ],
    code: [
      {
        layer: "ui",
        emoji: "⌨️",
        title: "sendMessage",
        file: "useAssistantChat.ts",
        method: "postAssistantChat('hi')",
        handsOff: "router → ChatService.chat",
        body: "Same pipeline entry as every message.",
      },
      {
        layer: "rag",
        emoji: "📉",
        title: "retrieve_context → []",
        file: "rag/retrieve.py + relevance.py",
        method: "max_distance_for_query() rejects weak hits",
        body: "Short queries use stricter cosine thresholds.",
        handsOff: "context_block = None",
        code: "retrieved = []\nformat_context_block skipped",
      },
      {
        layer: "service",
        emoji: "📝",
        title: "Prompt without KB",
        file: "prompts.py",
        method: "build_system_prompt(None)",
        body: "Base Chaser boundaries only.",
        handsOff: "llm.complete",
      },
      {
        layer: "llm",
        emoji: "🤖",
        title: "complete()",
        file: "llm.py",
        method: "build_llm_client().complete(messages)",
        handsOff: "citations = []",
        body: "No to_assistant_citation calls.",
      },
      {
        layer: "response",
        emoji: "🖥️",
        title: "UI",
        file: "AssistantChatPanel.tsx",
        method: "no AssistantMessageSources",
        body: "Only Markdown greeting in the bubble.",
      },
    ],
  },
];