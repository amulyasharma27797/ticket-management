type TicketDisplayIdProps = {
  displayId: string;
  className?: string;
};

export default function TicketDisplayId({ displayId, className = "" }: TicketDisplayIdProps) {
  return (
    <span
      className={`font-mono text-[11px] font-semibold tracking-wide text-slate-500 dark:text-slate-400 ${className}`}
      title="Ticket number — ask Chaser with this ID"
    >
      {displayId}
    </span>
  );
}