import PageShell from "../components/layout/PageShell";
import AssistantChatPanel from "../components/assistant/AssistantChatPanel";
import AssistantRagIngestControl from "../components/assistant/AssistantRagIngestControl";
import { ASSISTANT_DISPLAY_NAME } from "../utils/assistantMessages";

export default function AssistantPage() {
  return (
    <PageShell fill className="p-4 sm:p-5">
      <div className="mx-auto flex h-full min-h-0 w-full max-w-3xl flex-col">
        <div className="mb-4 shrink-0 animate-fade-up">
          <p className="section-label">{ASSISTANT_DISPLAY_NAME}</p>
          <h1 className="mt-1 text-2xl font-bold text-slate-900 dark:text-white sm:text-3xl">
            Ask {ASSISTANT_DISPLAY_NAME} a question
          </h1>
          <p className="mt-2 text-sm text-slate-500 dark:text-slate-400">
            Same chat as the popup on the dashboard — messages stay in this browser session.
          </p>
        </div>

        <AssistantRagIngestControl variant="banner" />

        <div
          className="page-card flex min-h-[min(28rem,60vh)] flex-1 flex-col overflow-hidden animate-fade-up"
          style={{ animationDelay: "0.05s" }}
        >
          <AssistantChatPanel headerMode="full" showHeader />
        </div>
      </div>
    </PageShell>
  );
}
