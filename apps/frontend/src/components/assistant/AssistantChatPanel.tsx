import { FormEvent, useEffect, useRef } from "react";
import { Link, useNavigate } from "react-router-dom";

import { useAssistantChatContext } from "../../hooks/useAssistantChatContext";
import type { AssistantPopupAnchor } from "../../context/assistantChatContext";
import {
  ASSISTANT_DISPLAY_NAME,
  ASSISTANT_WARMING_UP_HINT,
  isGreetingOnlyThread,
} from "../../utils/assistantMessages";
import AssistantStarterPrompts from "./AssistantStarterPrompts";
import AssistantMessageContent from "./AssistantMessageContent";
import AssistantMessageSources from "./AssistantMessageSources";
import AssistantToolStatus from "./AssistantToolStatus";
import AssistantPendingActionCard from "./AssistantPendingAction";
import AssistantRagIngestControl from "./AssistantRagIngestControl";
import { inputClassName } from "../../utils/authErrors";

type AssistantChatPanelProps = {
  compact?: boolean;
  showHeader?: boolean;
  /** `popup` = compact panel with close + Full page; `full` = full /assistant page with Open popup */
  headerMode?: "popup" | "full";
  onClose?: () => void;
};

function PopupCloseButton({ onClick }: { onClick: () => void }) {
  return (
    <button
      type="button"
      onClick={onClick}
      className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full border border-slate-200/90 bg-white text-slate-500 shadow-sm transition hover:border-slate-300 hover:bg-slate-50 hover:text-slate-800 dark:border-slate-600 dark:bg-slate-900 dark:text-slate-400 dark:hover:border-slate-500 dark:hover:bg-slate-800 dark:hover:text-white"
      aria-label={`Close ${ASSISTANT_DISPLAY_NAME}`}
    >
      <svg viewBox="0 0 24 24" className="h-4 w-4" aria-hidden>
        <path
          fill="none"
          stroke="currentColor"
          strokeLinecap="round"
          strokeWidth="2"
          d="M7 7l10 10M17 7 7 17"
        />
      </svg>
    </button>
  );
}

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
  headerMode = "popup",
  onClose,
}: AssistantChatPanelProps) {
  const navigate = useNavigate();
  const {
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
    activePending,
    confirmPendingAction,
    cancelPendingAction,
  } = useAssistantChatContext();
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (!sending) {
      inputRef.current?.focus();
    }
  }, [sending]);

  function handleOpenPopup() {
    const preferSidebar = window.matchMedia("(min-width: 1280px)").matches;
    const anchor: AssistantPopupAnchor = preferSidebar ? "sidebar" : "viewport";
    navigate("/", { state: { openAssistant: anchor } });
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const text = draft;
    await sendMessage(text);
    requestAnimationFrame(() => inputRef.current?.focus());
  }

  const isFullPage = headerMode === "full" && !compact;
  const headerClassName = isFullPage
    ? "flex shrink-0 items-center gap-2 rounded-t-2xl border-b border-slate-300/90 bg-gradient-to-r from-sky-500/10 via-indigo-500/10 to-violet-500/10 px-4 py-3 dark:border-slate-700/90 sm:gap-3"
    : "flex shrink-0 items-center gap-2 border-b border-slate-300/90 bg-gradient-to-r from-sky-500/10 via-indigo-500/10 to-violet-500/10 px-4 py-3 dark:border-slate-800 sm:gap-3";
  const composerClassName = isFullPage
    ? "flex shrink-0 gap-2 rounded-b-2xl border-t border-slate-300/90 bg-white/50 p-3 pb-[max(0.75rem,env(safe-area-inset-bottom))] backdrop-blur-sm dark:border-slate-700/90 dark:bg-slate-900/40"
    : "flex shrink-0 gap-2 border-t border-slate-300/90 p-3 pb-[max(0.75rem,env(safe-area-inset-bottom))] dark:border-slate-800";

  return (
    <div className={`flex min-h-0 flex-col ${compact ? "h-full" : "flex-1"}`}>
      {showHeader ? (
        <div className={headerClassName}>
          <div className="min-w-0 flex-1">
            <p className="text-xs font-semibold uppercase tracking-wider text-sky-600 dark:text-sky-400">
              Support
            </p>
            <p className="truncate text-sm font-semibold text-slate-900 dark:text-white">
              {ASSISTANT_DISPLAY_NAME}
            </p>
          </div>
          <div className="flex shrink-0 flex-wrap items-center justify-end gap-1">
            {headerMode !== "full" ? <AssistantRagIngestControl variant="inline" /> : null}
            <button
              type="button"
              onClick={clearChat}
              className="rounded-lg px-2 py-1 text-xs font-medium text-slate-500 transition hover:bg-slate-200/60 hover:text-slate-800 dark:hover:bg-slate-800 dark:hover:text-slate-200"
            >
              Clear
            </button>
            {headerMode === "full" ? (
              <button
                type="button"
                onClick={handleOpenPopup}
                className="rounded-lg px-2 py-1 text-xs font-medium text-sky-600 transition hover:bg-sky-500/10 dark:text-sky-400"
              >
                Open popup
              </button>
            ) : (
              <Link
                to="/assistant"
                onClick={onClose}
                className="rounded-lg px-2 py-1 text-xs font-medium text-sky-600 transition hover:bg-sky-500/10 dark:text-sky-400"
              >
                Full page
              </Link>
            )}
          </div>
          {onClose && headerMode === "popup" ? (
            <PopupCloseButton onClick={onClose} />
          ) : null}
        </div>
      ) : null}

      {memoryReady === false ? (
        <p className="mx-3 mt-3 shrink-0 rounded-xl border border-amber-200/80 bg-amber-50/90 px-3 py-2 text-xs leading-relaxed text-amber-950 dark:border-amber-900/50 dark:bg-amber-950/40 dark:text-amber-100">
          Chaser memory tables are missing. Restart the backend (or run{" "}
          <code className="rounded bg-amber-100 px-1 dark:bg-amber-900/60">alembic upgrade head</code>
          ) so migrations apply, then refresh this page.
        </p>
      ) : null}
      {llmReady === false ? (
        <p className="mx-3 mt-3 shrink-0 rounded-xl border border-violet-200/80 bg-violet-50/90 px-3 py-2 text-xs leading-relaxed text-violet-900 dark:border-violet-900/50 dark:bg-violet-950/40 dark:text-violet-100">
          {ASSISTANT_WARMING_UP_HINT}
        </p>
      ) : null}

      <div
        className={`app-scrollbar min-h-0 flex-1 space-y-3 overflow-y-auto p-3 ${compact ? "" : "sm:p-4"}`}
      >
        {historyLoading ? <TypingIndicator /> : null}
        {!historyLoading && isGreetingOnlyThread(messages) ? (
          <AssistantStarterPrompts
            disabled={sending || !memoryReady}
            onSelect={(text) => void sendMessage(text)}
          />
        ) : null}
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
              {message.role === "assistant" && message.toolStatus?.length ? (
                <AssistantToolStatus lines={message.toolStatus} />
              ) : null}
              {message.role === "assistant" && message.citations?.length ? (
                <AssistantMessageSources citations={message.citations} />
              ) : null}
            </div>
          </div>
        ))}
        {sending ? <TypingIndicator /> : null}
        {activePending ? (
          <div className="flex max-w-[90%] justify-start">
            <AssistantPendingActionCard
              pending={activePending}
              disabled={sending}
              onConfirm={confirmPendingAction}
              onCancel={cancelPendingAction}
            />
          </div>
        ) : null}
        <div ref={bottomRef} />
      </div>

      <form onSubmit={handleSubmit} className={composerClassName}>
        <input
          ref={inputRef}
          type="text"
          value={draft}
          onChange={(event) => setDraft(event.target.value)}
          placeholder="Ask something…"
          autoComplete="off"
          className={inputClassName(false, "min-w-0 flex-1 text-sm")}
          aria-label={`Message to ${ASSISTANT_DISPLAY_NAME}`}
        />
        <button
          type="submit"
          disabled={sending || !draft.trim() || !memoryReady}
          className="rounded-xl bg-gradient-to-br from-sky-500 to-indigo-600 px-3.5 py-2 text-sm font-semibold text-white shadow-glow transition hover:-translate-y-0.5 disabled:translate-y-0 disabled:opacity-50"
        >
          Send
        </button>
      </form>
    </div>
  );
}
