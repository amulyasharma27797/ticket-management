type AssistantToolStatusProps = {
  lines: string[];
};

export default function AssistantToolStatus({ lines }: AssistantToolStatusProps) {
  if (!lines.length) return null;

  return (
    <ul className="mt-2.5 space-y-1 border-t border-slate-100 pt-2 dark:border-slate-700/80">
      {lines.map((line) => (
        <li
          key={line}
          className="flex items-start gap-1.5 text-[11px] leading-snug text-emerald-700 dark:text-emerald-400"
        >
          <span className="mt-0.5 shrink-0" aria-hidden>
            🔧
          </span>
          <span>{line}</span>
        </li>
      ))}
    </ul>
  );
}