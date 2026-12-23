import { useCallback, useEffect, useState } from "react";

import { fetchAssistantHealth, postAssistantIngest } from "../../api/assistant";
import { ApiError } from "../../api/client";
import { useAuth } from "../../hooks/useAuth";
import { useAssistantChatContext } from "../../hooks/useAssistantChatContext";
import { isAdminUser } from "../../utils/ticketPermissions";

type AssistantRagIngestControlProps = {
  variant?: "inline" | "banner";
};

type SyncVisualState = "idle" | "success" | "error";

const RESET_MS = 3500;

function ingestErrorMessage(error: unknown): string {
  if (error instanceof ApiError) {
    if (error.code === "FORBIDDEN") {
      return "Only admins can sync the knowledge base.";
    }
    if (error.code === "SERVICE_UNAVAILABLE") {
      return "Set LLM_API_KEY and CHROMA_HOST, then restart the backend.";
    }
    if (error.code === "INGEST_ERROR") {
      return error.message || "Ingest failed. Check backend logs.";
    }
  }
  return "Could not sync the knowledge base. Try again in a moment.";
}

function syncButtonClass(visual: SyncVisualState, ingesting: boolean): string {
  const base =
    "shrink-0 rounded-lg px-2 py-1 text-xs font-semibold text-white transition disabled:opacity-60";
  if (ingesting) {
    return `${base} bg-amber-500 hover:bg-amber-600 dark:bg-amber-600`;
  }
  if (visual === "success") {
    return `${base} bg-emerald-600 hover:bg-emerald-700 dark:bg-emerald-600`;
  }
  if (visual === "error") {
    return `${base} bg-red-600 hover:bg-red-700 dark:bg-red-600`;
  }
  return `${base} bg-amber-500 hover:bg-amber-600 dark:bg-amber-600`;
}

function bannerButtonClass(visual: SyncVisualState, ingesting: boolean): string {
  const base =
    "shrink-0 rounded-lg px-3 py-1.5 text-xs font-semibold text-white transition disabled:opacity-60";
  if (ingesting) {
    return `${base} bg-amber-500 hover:bg-amber-600`;
  }
  if (visual === "success") {
    return `${base} bg-emerald-600 hover:bg-emerald-700`;
  }
  if (visual === "error") {
    return `${base} bg-red-600 hover:bg-red-700`;
  }
  return `${base} bg-amber-500 hover:bg-amber-600`;
}

export default function AssistantRagIngestControl({
  variant = "inline",
}: AssistantRagIngestControlProps) {
  const { user } = useAuth();
  const { appendAssistantNotice } = useAssistantChatContext();
  const [ragReady, setRagReady] = useState<boolean | null>(null);
  const [chunkCount, setChunkCount] = useState<number | null>(null);
  const [ingesting, setIngesting] = useState(false);
  const [visualState, setVisualState] = useState<SyncVisualState>("idle");

  const loadHealth = useCallback(async () => {
    try {
      const health = await fetchAssistantHealth();
      setRagReady(health.rag?.ready ?? false);
      setChunkCount(health.rag?.chunk_count ?? 0);
    } catch {
      setRagReady(null);
      setChunkCount(null);
    }
  }, []);

  useEffect(() => {
    void loadHealth();
  }, [loadHealth]);

  useEffect(() => {
    if (visualState === "idle") return;
    const timer = window.setTimeout(() => setVisualState("idle"), RESET_MS);
    return () => window.clearTimeout(timer);
  }, [visualState]);

  if (!isAdminUser(user)) {
    return null;
  }

  async function handleIngest() {
    setIngesting(true);
    setVisualState("idle");
    try {
      const result = await postAssistantIngest();
      const supportDocs = result.support?.documents;
      const internalDocs = result.internal?.ingested ? result.internal.documents : 0;
      const breakdown =
        supportDocs != null && internalDocs > 0
          ? ` (${supportDocs} help articles + ${internalDocs} phase docs)`
          : "";
      const message = `Knowledge base synced — ${result.chunks} chunks from ${result.documents} documents${breakdown}.`;
      appendAssistantNotice(message);
      setVisualState("success");
      await loadHealth();
    } catch (error) {
      const message = `Knowledge base sync failed. ${ingestErrorMessage(error)}`;
      appendAssistantNotice(message);
      setVisualState("error");
    } finally {
      setIngesting(false);
    }
  }

  const statusLabel =
    ragReady === null
      ? "RAG status unknown"
      : ragReady
        ? `Knowledge base ready (${chunkCount ?? 0} chunks)`
        : "Knowledge base not ingested yet";

  const buttonLabel = ingesting
    ? "Syncing…"
    : visualState === "success"
      ? "Synced"
      : visualState === "error"
        ? "Sync failed"
        : variant === "banner"
          ? "Sync knowledge base"
          : "Sync KB";

  if (variant === "banner") {
    return (
      <div className="mb-4 shrink-0 rounded-xl border border-amber-200/80 bg-amber-50/90 px-3 py-2.5 dark:border-amber-900/50 dark:bg-amber-950/30">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="min-w-0">
            <p className="text-xs font-semibold uppercase tracking-wide text-amber-800 dark:text-amber-200">
              Admin · RAG
            </p>
            <p className="text-sm text-amber-900/90 dark:text-amber-100/90">{statusLabel}</p>
          </div>
          <button
            type="button"
            onClick={() => void handleIngest()}
            disabled={ingesting}
            className={bannerButtonClass(visualState, ingesting)}
          >
            {buttonLabel}
          </button>
        </div>
      </div>
    );
  }

  return (
    <button
      type="button"
      onClick={() => void handleIngest()}
      disabled={ingesting}
      title={statusLabel}
      className={syncButtonClass(visualState, ingesting)}
    >
      {buttonLabel}
    </button>
  );
}