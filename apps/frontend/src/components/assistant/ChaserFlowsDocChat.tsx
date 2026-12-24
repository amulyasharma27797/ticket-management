import { FormEvent, useCallback, useEffect, useRef, useState } from "react";

import { fetchAssistantHealth, postAssistantInternalIngest } from "../../api/assistant";
import { ApiError } from "../../api/client";
import { useAssistantChat } from "../../hooks/useAssistantChat";
import { useAuth } from "../../hooks/useAuth";
import type { ChatMessage } from "../../api/assistantTypes";
import { ASSISTANT_FLOWS_CONVERSATION_STORAGE_KEY } from "../../utils/assistantMessages";
import { FLOWS_DOC_STARTER_PROMPTS } from "../../utils/flowsAssistantStarterPrompts";
import { inputClassName } from "../../utils/authErrors";
import AssistantMessageContent from "./AssistantMessageContent";
import AssistantMessageSources from "./AssistantMessageSources";
import AssistantStarterPrompts from "./AssistantStarterPrompts";
import AssistantToolStatus from "./AssistantToolStatus";

function buildFlowsDocGreeting(name: string): ChatMessage {
  return {
    id: "flows-doc-greeting",
    role: "assistant",
    content: `Hi ${name.split(" ")[0] || "there"} — I’m Chaser in **flows doc mode**. Ask about AI phases, architecture, and how this assistant is built (answers come from \`docs/ai-phases\` after an admin sync).`,
  };
}

function buildFlowsDocGreetingMessages(name: string): ChatMessage[] {
  return [buildFlowsDocGreeting(name)];
}

export default function ChaserFlowsDocChat() {
  const { user } = useAuth();
  const userName = user?.name ?? "Admin";
  const {
    messages,
    draft,
    setDraft,
    sending,
    sendMessage,
    llmReady,
    memoryReady,
    historyLoading,
  } = useAssistantChat(userName, {
    ragScope: "internal",
    conversationStorageKey: ASSISTANT_FLOWS_CONVERSATION_STORAGE_KEY,
    buildGreeting: buildFlowsDocGreetingMessages,
  });

  const [internalRagReady, setInternalRagReady] = useState<boolean | null>(null);
  const [ingesting, setIngesting] = useState(false);
  const [ingestNote, setIngestNote] = useState<string | null>(null);
  const transcriptRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const el = transcriptRef.current;
    if (!el) return;
    el.scrollTop = el.scrollHeight;
  }, [messages, sending]);

  const loadHealth = useCallback(async () => {
    try {
      const health = await fetchAssistantHealth();
      setInternalRagReady(health.rag?.internal?.ready ?? false);
    } catch {
      setInternalRagReady(null);
    }
  }, []);

  useEffect(() => {
    void loadHealth();
  }, [loadHealth]);

  async function handleIngestInternal() {
    setIngesting(true);
    setIngestNote(null);
    try {
      const result = await postAssistantInternalIngest();
      setIngestNote(
        `Synced ${result.chunks} chunks from ${result.documents} phase docs.`,
      );
      await loadHealth();
    } catch (error) {
      const detail =
        error instanceof ApiError ? error.message : "Could not sync phase docs.";
      setIngestNote(`Sync failed: ${detail}`);
    } finally {
      setIngesting(false);
    }
  }

  function onSubmit(event: FormEvent) {
    event.preventDefault();
    void sendMessage(draft);
  }

  const showStarters =
    !historyLoading &&
    messages.length === 1 &&
    messages[0]?.role === "assistant";

  return (
    <section className="mt-10 rounded-2xl border border-violet-200/80 bg-white/80 p-4 shadow-lg dark:border-violet-900/40 dark:bg-slate-950/80 sm:p-6">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wide text-violet-700 dark:text-violet-300">
            Ask Chaser about the codebase
          </p>
          <h2 className="mt-1 text-lg font-bold text-slate-900 dark:text-white">
            Phase docs (RAG)
          </h2>
          <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">
            {internalRagReady
              ? "Internal docs collection is ready."
              : internalRagReady === false
                ? "Sync phase markdown into Chroma once before asking detailed questions."
                : "Checking RAG status…"}
          </p>
        </div>
        <button
          type="button"
          onClick={() => void handleIngestInternal()}
          disabled={ingesting}
          className="shrink-0 rounded-lg bg-violet-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-violet-700 disabled:opacity-60"
        >
          {ingesting ? "Syncing…" : "Sync phase docs"}
        </button>
      </div>
      {ingestNote ? (
        <p className="mt-2 text-xs text-slate-600 dark:text-slate-400">{ingestNote}</p>
      ) : null}

      <div
        ref={transcriptRef}
        className="app-scrollbar mt-4 max-h-[min(420px,50vh)] space-y-3 overflow-y-auto overscroll-contain pr-1"
      >
        {messages.map((message) => (
          <div
            key={message.id}
            className={
              message.role === "user"
                ? "ml-8 rounded-2xl bg-sky-600 px-3 py-2 text-sm text-white"
                : "mr-4 rounded-2xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-900"
            }
          >
            <AssistantMessageContent content={message.content} variant={message.role} />
            {message.toolStatus?.length ? (
              <AssistantToolStatus lines={message.toolStatus} />
            ) : null}
            {message.citations?.length ? (
              <AssistantMessageSources citations={message.citations} />
            ) : null}
          </div>
        ))}
        {sending ? (
          <p className="text-xs text-slate-500 dark:text-slate-400">Chaser is thinking…</p>
        ) : null}
      </div>

      {showStarters ? (
        <div className="mt-3">
          <AssistantStarterPrompts
            prompts={FLOWS_DOC_STARTER_PROMPTS}
            onSelect={(text) => void sendMessage(text)}
          />
        </div>
      ) : null}

      <form onSubmit={onSubmit} className="mt-4 flex min-w-0 gap-2">
        <input
          type="text"
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
          disabled={sending || !memoryReady || llmReady === false}
          autoComplete="off"
          placeholder={
            llmReady === false
              ? "LLM not configured"
              : "Ask about ai-phase docs…"
          }
          className={`${inputClassName(false)} min-w-0 flex-1 text-sm !mt-0 placeholder:text-slate-400 dark:placeholder:text-slate-500`}
          aria-label="Question about Chaser phase docs"
        />
        <button
          type="submit"
          disabled={sending || !draft.trim() || !memoryReady || llmReady === false}
          className="shrink-0 rounded-xl bg-sky-600 px-4 py-2 text-sm font-semibold text-white hover:bg-sky-700 disabled:opacity-50"
        >
          Send
        </button>
      </form>
    </section>
  );
}