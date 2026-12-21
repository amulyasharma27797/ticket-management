import { ASSISTANT_DISPLAY_NAME } from "../../utils/assistantMessages";
import { ChaserIcon } from "../../utils/sidebarIcons";
import Tooltip from "../ui/Tooltip";

type AssistantLauncherButtonProps = {
  onClick: () => void;
  active?: boolean;
  className?: string;
};

export default function AssistantLauncherButton({
  onClick,
  active = false,
  className = "",
}: AssistantLauncherButtonProps) {
  return (
    <Tooltip
      forceHidden={active}
      content={
        <div className="space-y-0.5">
          <p className="text-sm font-semibold text-slate-900 dark:text-white">
            {ASSISTANT_DISPLAY_NAME}
          </p>
          <p className="text-xs font-normal text-slate-500 dark:text-slate-400">
            Your support sidekick
          </p>
        </div>
      }
      label={ASSISTANT_DISPLAY_NAME}
      side="left"
    >
      <button
        type="button"
        onClick={(event) => {
          onClick();
          event.currentTarget.blur();
        }}
        aria-label={`Open ${ASSISTANT_DISPLAY_NAME}`}
        aria-expanded={active}
        className={`flex h-11 w-11 items-center justify-center rounded-full border-2 text-white shadow-glow transition hover:-translate-y-0.5 hover:shadow-glow-lg ${
          active
            ? "border-violet-300 bg-gradient-to-br from-violet-500 to-fuchsia-600 ring-2 ring-violet-400/50"
            : "border-transparent bg-gradient-to-br from-violet-500 to-indigo-600"
        } ${className}`}
      >
        <ChaserIcon className="h-6 w-6" />
      </button>
    </Tooltip>
  );
}
