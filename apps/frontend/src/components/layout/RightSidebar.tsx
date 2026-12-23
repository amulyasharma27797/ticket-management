import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { useAssistantChatContext } from "../../hooks/useAssistantChatContext";
import { fetchTeamMembers, type TeamMember } from "../../api/users";
import AssistantChatPanel from "../assistant/AssistantChatPanel";
import AssistantLauncherButton from "../assistant/AssistantLauncherButton";
import TeamMemberAvatar from "../team/TeamMemberAvatar";
import Tooltip from "../ui/Tooltip";

type RightSidebarProps = {
  className?: string;
};

export default function RightSidebar({ className = "" }: RightSidebarProps) {
  const { isOpen, popupAnchor, toggle, close } = useAssistantChatContext();
  const sidebarChatOpen = isOpen && popupAnchor === "sidebar";
  const [teamMembers, setTeamMembers] = useState<TeamMember[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!sidebarChatOpen) return undefined;
    function onKeyDown(event: KeyboardEvent) {
      if (event.key === "Escape") close();
    }
    document.addEventListener("keydown", onKeyDown);
    return () => document.removeEventListener("keydown", onKeyDown);
  }, [sidebarChatOpen, close]);

  useEffect(() => {
    fetchTeamMembers()
      .then(setTeamMembers)
      .catch(() => setTeamMembers([]))
      .finally(() => setLoading(false));
  }, []);

  return (
    <aside
      className={`relative z-40 hidden min-h-0 w-[4.5rem] shrink-0 flex-col items-center overflow-visible border-l border-slate-300/90 bg-white/95 py-4 backdrop-blur-xl dark:border-slate-800/80 dark:bg-slate-950/95 xl:flex ${className}`}
    >
      <div className="w-full shrink-0 px-1 pb-3">
        <p className="text-center text-[10px] font-semibold uppercase tracking-[0.14em] text-slate-500 dark:text-slate-400">
          Team
        </p>
      </div>

      <div className="scrollbar-hidden w-full min-h-0 max-h-[50%] flex-1 overflow-y-auto overflow-x-hidden px-1 pt-1">
        <div className="flex flex-col items-center gap-3 pb-2">
          {loading ? (
            <div className="h-6 w-6 animate-spin rounded-full border-2 border-sky-500 border-t-transparent" />
          ) : teamMembers.length === 0 ? (
            <p className="px-2 text-center text-[10px] leading-relaxed text-slate-400 dark:text-slate-500">
              No team members
            </p>
          ) : (
            teamMembers.map((member) => (
              <TeamMemberAvatar key={member.id} member={member} tooltipPortaled />
            ))
          )}
        </div>
      </div>

      <div className="relative mt-auto flex w-full shrink-0 flex-col items-center gap-3 pt-4">
        {sidebarChatOpen ? <h2 className="sr-only">Chaser</h2> : null}
        {sidebarChatOpen ? (
          <div
            className="absolute bottom-0 right-full z-50 mb-0 mr-3 flex h-[min(32rem,70vh)] w-96 max-w-[calc(100vw-6rem)] flex-col overflow-hidden rounded-2xl border border-slate-200/80 bg-white/95 shadow-2xl shadow-indigo-500/15 backdrop-blur-xl animate-fade-up dark:border-slate-700 dark:bg-slate-950/95"
            role="dialog"
            aria-label="Chaser chat"
          >
            <AssistantChatPanel compact showHeader onClose={close} />
          </div>
        ) : null}
        <span data-assistant-launcher="true">
          <AssistantLauncherButton
            active={sidebarChatOpen}
            onClick={() => toggle("sidebar")}
          />
        </span>
        <Tooltip
          content={
            <p className="text-sm font-semibold text-slate-900 dark:text-white">Create ticket</p>
          }
          label="Create ticket"
          side="left"
        >
          <Link
            to="/tickets/new"
            className="flex h-11 w-11 items-center justify-center rounded-full bg-gradient-to-br from-sky-500 to-indigo-600 text-xl font-bold text-white shadow-glow transition hover:-translate-y-0.5 hover:shadow-glow-lg"
          >
            +
          </Link>
        </Tooltip>
      </div>
    </aside>
  );
}