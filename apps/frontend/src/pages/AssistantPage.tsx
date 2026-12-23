import { Link } from "react-router-dom";

import PageShell from "../components/layout/PageShell";
import AssistantChatPanel from "../components/assistant/AssistantChatPanel";
import AssistantRagIngestControl from "../components/assistant/AssistantRagIngestControl";
import { useAuth } from "../hooks/useAuth";
import { isAdminUser } from "../utils/ticketPermissions";
import { ASSISTANT_DISPLAY_NAME } from "../utils/assistantMessages";

export default function AssistantPage() {
  const { user } = useAuth();
  const showFlowsLink = isAdminUser(user);

  return (
    <PageShell fill className="p-4 sm:p-5">
      <div className="mx-auto flex h-full min-h-0 w-full max-w-3xl flex-col">
        <div className="mb-4 shrink-0 animate-fade-up">
          <p className="section-label">{ASSISTANT_DISPLAY_NAME}</p>
          <h1 className="mt-1 text-2xl font-bold text-slate-900 dark:text-white sm:text-3xl">
            Ask {ASSISTANT_DISPLAY_NAME} a question
          </h1>
          <p className="mt-2 text-sm leading-relaxed text-slate-500 dark:text-slate-400">
            Same thread as the dashboard popup. History is stored on the server and reloads when you
            return (use <strong className="font-medium text-slate-600 dark:text-slate-300">Clear</strong>{" "}
            to start fresh).
            {showFlowsLink ? (
              <>
                {" "}
                <Link to="/assistant/flows" className="font-medium text-sky-600 dark:text-sky-400">
                  Explore how Chaser works
                </Link>
                .
              </>
            ) : null}
          </p>
        </div>

        <AssistantRagIngestControl variant="banner" />

        <div
          className="page-card flex min-h-[min(28rem,60vh)] flex-1 flex-col overflow-hidden p-0 animate-fade-up"
          style={{ animationDelay: "0.05s" }}
        >
          <AssistantChatPanel headerMode="full" showHeader />
        </div>
      </div>
    </PageShell>
  );
}
