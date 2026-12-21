import { useId, useState } from "react";

import type { AssistantCitation } from "../../api/assistantTypes";

type AssistantMessageSourcesProps = {
  citations: AssistantCitation[];
};

const RAG_OR_MCP = new Set(["rag", "mcp"]);

export default function AssistantMessageSources({ citations }: AssistantMessageSourcesProps) {
  const [expanded, setExpanded] = useState(false);
  const panelId = useId();
  const visible = citations.filter((c) => !c.origin || RAG_OR_MCP.has(c.origin));

  if (visible.length === 0) {
    return null;
  }

  const label = visible.length === 1 ? "Sources" : `Sources (${visible.length})`;

  return (
    <div className="mt-3 border-t border-slate-200/80 pt-2 dark:border-slate-700">
      <button
        type="button"
        onClick={() => setExpanded((prev) => !prev)}
        aria-expanded={expanded}
        aria-controls={panelId}
        className="flex w-full items-center justify-between gap-2 rounded-lg border border-slate-200/80 bg-slate-50/90 px-2.5 py-2 text-left text-xs font-semibold text-sky-700 transition hover:border-sky-200 hover:bg-sky-50 dark:border-slate-600 dark:bg-slate-800/60 dark:text-sky-400 dark:hover:border-sky-800 dark:hover:bg-sky-950/50"
      >
        <span className="flex items-center gap-1.5">
          <svg viewBox="0 0 24 24" className="h-3.5 w-3.5 shrink-0" fill="currentColor" aria-hidden>
            <path d="M6 4h12a2 2 0 0 1 2 2v13.5a.5.5 0 0 1-.75.43L12 17.5l-7.25 2.43A.5.5 0 0 1 4 19.5V6a2 2 0 0 1 2-2Z" />
          </svg>
          {label}
        </span>
        <svg
          viewBox="0 0 24 24"
          className={`h-4 w-4 shrink-0 text-slate-500 transition-transform dark:text-slate-400 ${expanded ? "rotate-180" : ""}`}
          fill="currentColor"
          aria-hidden
        >
          <path d="M7.4 9.6 12 14.2l4.6-4.6 1.4 1.4-6 6-6-6 1.4-1.4Z" />
        </svg>
      </button>

      {expanded ? (
        <ul id={panelId} className="mt-2 max-h-48 space-y-2 overflow-y-auto app-scrollbar">
          {visible.map((citation) => (
            <li
              key={`${citation.source}-${citation.origin ?? "rag"}`}
              className="rounded-lg border border-slate-200/60 bg-white px-2.5 py-2 dark:border-slate-700 dark:bg-slate-950/40"
            >
              <p className="text-[11px] font-semibold leading-snug text-slate-800 dark:text-slate-100">
                {citation.source}
              </p>
              {citation.excerpt ? (
                <p className="mt-1 text-[11px] leading-snug text-slate-600 dark:text-slate-300">
                  {citation.excerpt}
                </p>
              ) : null}
            </li>
          ))}
        </ul>
      ) : null}
    </div>
  );
}