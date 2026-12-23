import {
  ASSISTANT_STARTER_PROMPTS,
  type AssistantStarterPrompt,
} from "../../utils/assistantStarterPrompts";

type AssistantStarterPromptsProps = {
  disabled?: boolean;
  prompts?: AssistantStarterPrompt[];
  onSelect: (message: string) => void;
};

export default function AssistantStarterPrompts({
  disabled,
  prompts = ASSISTANT_STARTER_PROMPTS,
  onSelect,
}: AssistantStarterPromptsProps) {
  return (
    <div className="flex flex-col gap-2 px-1 pb-1 pt-2">
      <p className="text-[11px] font-medium uppercase tracking-wide text-slate-400 dark:text-slate-500">
        Try asking
      </p>
      <div className="flex flex-wrap gap-2">
        {prompts.map((prompt) => (
          <button
            key={prompt.label}
            type="button"
            disabled={disabled}
            onClick={() => onSelect(prompt.message)}
            className="rounded-full border border-slate-200 bg-white px-3 py-1.5 text-left text-xs font-medium text-slate-700 shadow-sm transition hover:border-sky-300 hover:bg-sky-50 hover:text-sky-900 disabled:opacity-50 dark:border-slate-600 dark:bg-slate-900 dark:text-slate-200 dark:hover:border-sky-700 dark:hover:bg-sky-950/50"
          >
            {prompt.label}
          </button>
        ))}
      </div>
    </div>
  );
}