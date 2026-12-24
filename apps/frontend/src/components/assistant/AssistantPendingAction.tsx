import type { AssistantPendingAction as PendingAction } from "../../api/assistantTypes";

type AssistantPendingActionProps = {
  pending: PendingAction;
  disabled?: boolean;
  onConfirm: (actionId: string) => void;
  onCancel: () => void;
};

function pendingHeading(pending: PendingAction): string {
  switch (pending.kind) {
    case "create_ticket":
      return "Confirm ticket draft";
    case "update_status":
      return "Confirm status change";
    case "update_description":
      return "Confirm description update";
    case "assign_ticket":
      return "Confirm assignment";
    default:
      return "Confirm change";
  }
}

export default function AssistantPendingActionCard({
  pending,
  disabled,
  onConfirm,
  onCancel,
}: AssistantPendingActionProps) {
  const heading = pendingHeading(pending);

  return (
    <div className="mt-3 w-full rounded-xl border border-amber-200/90 bg-amber-50/90 p-3 dark:border-amber-800/60 dark:bg-amber-950/30">
      <p className="text-[10px] font-bold uppercase tracking-wide text-amber-800 dark:text-amber-300">
        {heading}
      </p>

      {pending.kind === "create_ticket" ? (
        <>
          <p className="mt-1 text-sm font-semibold text-slate-900 dark:text-white">{pending.title}</p>
          <p className="mt-1 text-xs leading-relaxed text-slate-600 dark:text-slate-300">
            {pending.description}
          </p>
          <p className="mt-1 text-[11px] text-slate-500 dark:text-slate-400">
            Priority: {pending.priority} · Assignee: {pending.assigneeName}
          </p>
        </>
      ) : null}

      {pending.kind === "update_status" ? (
        <>
          <p className="mt-1 text-sm font-semibold text-slate-900 dark:text-white">
            {pending.ticketDisplayId} · {pending.ticketTitle}
          </p>
          <p className="mt-1 text-xs text-slate-600 dark:text-slate-300">
            {pending.currentStatus} → <span className="font-semibold">{pending.newStatus}</span>
          </p>
        </>
      ) : null}

      {pending.kind === "update_description" ? (
        <>
          <p className="mt-1 text-sm font-semibold text-slate-900 dark:text-white">
            {pending.ticketDisplayId} · {pending.ticketTitle}
          </p>
          <p className="mt-1 text-xs leading-relaxed text-slate-600 dark:text-slate-300">
            {pending.newDescription}
          </p>
        </>
      ) : null}

      {pending.kind === "assign_ticket" ? (
        <>
          <p className="mt-1 text-sm font-semibold text-slate-900 dark:text-white">
            {pending.ticketDisplayId} · {pending.ticketTitle}
          </p>
          <p className="mt-1 text-xs text-slate-600 dark:text-slate-300">
            Assign to <span className="font-semibold">{pending.assigneeName}</span>
          </p>
        </>
      ) : null}

      <div className="mt-3 flex flex-wrap gap-2">
        <button
          type="button"
          disabled={disabled}
          onClick={() => onConfirm(pending.actionId)}
          className="rounded-lg bg-emerald-600 px-3 py-1.5 text-xs font-semibold text-white transition hover:bg-emerald-500 disabled:opacity-50"
        >
          Confirm
        </button>
        <button
          type="button"
          disabled={disabled}
          onClick={onCancel}
          className="rounded-lg border border-slate-300 px-3 py-1.5 text-xs font-medium text-slate-700 transition hover:bg-white dark:border-slate-600 dark:text-slate-200 dark:hover:bg-slate-800 disabled:opacity-50"
        >
          Cancel
        </button>
      </div>
    </div>
  );
}
