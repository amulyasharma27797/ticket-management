import { FormEvent } from "react";
import { Link } from "react-router-dom";

import { useAssistantChatContext } from "../../hooks/useAssistantChatContext";
import {
  ASSISTANT_DISPLAY_NAME,
  ASSISTANT_WARMING_UP_HINT,
} from "../../utils/assistantMessages";
import AssistantMessageContent from "./AssistantMessageContent";
import { inputClassName } from "../../utils/authErrors";

type AssistantChatPanelProps = {
  compact?: boolean;
  showHeader?: boolean;
  onClose?: () => void;
};

function TypingIndicator() {
  return (
    <div className="flex justify-start">
      <div className="flex items-center gap-1 rounded-2xl border border-slate-200 bg-white px-4 py-3 dark:border-slate-700 dark:bg-slate-900">
        <span className="assistant-typing-dot" />
        <span className="assistant-typing-dot assistant-typing-dot-delay-1" />
        <span className="assistant-typing-dot assistant-typing-dot-delay-2" />
      </div>
    </div>
  );
}

export default function AssistantChatPanel({
  compact = false,
  showHeader = true,
  onClose,
}: AssistantChatPanelProps) {
  const {
    messages,
    draft,
    setDraft,
    sending,
    llmReady,
    bottomRef,
    sendMessage,
    clearChat,
  } = useAssistantChatContext();

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    await sendMessage(draft);
  }

  return (
    <div className={`flex min-h-0 flex-col ${compact ? "h-full" : "flex-1"}`}>
      {showHeader ? (
        <div className="flex shrink-0 items-center justify-between gap-2 border-b border-slate-200/80 bg-gradient-to-r from-sky-500/10 via-indigo-500/10 to-violet-500/10 px-4 py-3 dark:border-slate-800">
          <div className="min-w-0">
            <p className="text-xs font-semibold uppercase tracking-wider text-sky-600 dark:text-sky-400">
              Support
            </p>
            <p className="truncate text-sm font-semibold text-slate-900 dark:text-white">
              {ASSISTANT_DISPLAY_NAME}
            </p>
          </div>
          <div className="flex shrink-0 items-center gap-1">
            <button
              type="button"
              onClick={clearChat}
              className="rounded-lg px-2 py-1 text-xs font-medium text-slate-500 transition hover:bg-slate-200/60 hover:text-slate-800 dark:hover:bg-slate-800 dark:hover:text-slate-200"
            >
              Clear
            </button>
            <Link
              to="/assistant"
              onClick={onClose}
              className="rounded-lg px-2 py-1 text-xs font-medium text-sky-600 transition hover:bg-sky-500/10 dark:text-sky-400"
            >
              Full page
            </Link>
            {onClose ? (
              <button
                type="button"
                onClick={onClose}
                className="rounded-lg p-1.5 text-slate-500 transition hover:bg-slate-200/60 hover:text-slate-900 dark:hover:bg-slate-800 dark:hover:text-white"
                aria-label={`Close ${ASSISTANT_DISPLAY_NAME}`}
              >
                <svg viewBox="0 0 24 24" className="h-4 w-4" fill="currentColor">
                  <path d="M6.4 5 5 6.4 10.6 12 5 17.6 6.4 19 12 13.4 17.6 19 19 17.6 13.4 12 19 6.4Z" />
                </svg>
              </button>
            ) : null}
          </div>
        </div>
      ) : null}

      {llmReady === false ? (
        <p className="mx-3 mt-3 shrink-0 rounded-xl border border-violet-200/80 bg-violet-50/90 px-3 py-2 text-xs leading-relaxed text-violet-900 dark:border-violet-900/50 dark:bg-violet-950/40 dark:text-violet-100">
          {ASSISTANT_WARMING_UP_HINT}
        </p>
      ) : null}

      <div
        className={`app-scrollbar min-h-0 flex-1 space-y-3 overflow-y-auto p-3 ${compact ? "" : "sm:p-4"}`}
      >
        {messages.map((message) => (
          <div
            key={message.id}
            className={`flex ${message.role === "user" ? "justify-end" : "justify-start"}`}
          >
            <div
              className={`max-w-[90%] rounded-2xl px-3.5 py-2.5 text-sm leading-relaxed shadow-sm ${
                message.role === "user"
                  ? "bg-gradient-to-br from-sky-500 to-indigo-600 text-white"
                  : "border border-slate-200 bg-white text-slate-800 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100"
              }`}
            >
              <AssistantMessageContent
                content={message.content}
                variant={message.role === "user" ? "user" : "assistant"}
              />
            </div>
          </div>
        ))}
        {sending ? <TypingIndicator /> : null}
        <div ref={bottomRef} />
      </div>

      <form
        onSubmit={handleSubmit}
        className="flex shrink-0 gap-2 border-t border-slate-200 p-3 dark:border-slate-800"
      >
        <input
          type="text"
          value={draft}
          onChange={(event) => setDraft(event.target.value)}
          placeholder="Ask something…"
          disabled={sending}
          className={inputClassName(false, "min-w-0 flex-1 text-sm")}
          aria-label={`Message to ${ASSISTANT_DISPLAY_NAME}`}
        />
        <button
          type="submit"
          disabled={sending || !draft.trim()}
          className="rounded-xl bg-gradient-to-br from-sky-500 to-indigo-600 px-3.5 py-2 text-sm font-semibold text-white shadow-glow transition hover:-translate-y-0.5 disabled:translate-y-0 disabled:opacity-50"
        >
          Send
        </button>
      </form>
    </div>
  );
}
