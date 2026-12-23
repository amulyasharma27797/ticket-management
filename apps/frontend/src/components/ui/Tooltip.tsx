import { useCallback, useRef, useState, type ReactNode } from "react";
import { createPortal } from "react-dom";

type TooltipProps = {
  content: ReactNode;
  label: string;
  children: ReactNode;
  side?: "left" | "right";
  /** When true, tooltip stays hidden (e.g. parent control is active / open). */
  forceHidden?: boolean;
  /** Render tooltip in a portal (avoids overflow clipping in scroll areas). */
  portaled?: boolean;
};

const SIDE_CONFIG = {
  left: {
    position: "right-full top-1/2 mr-3 -translate-y-1/2 origin-right",
    enter: "translate-x-1 group-hover:translate-x-0 group-focus-within:translate-x-0",
    card: "tooltip-card-left",
  },
  right: {
    position: "left-full top-1/2 ml-3 -translate-y-1/2 origin-left",
    enter: "-translate-x-1 group-hover:translate-x-0 group-focus-within:translate-x-0",
    card: "tooltip-card-right",
  },
} as const;

function PortaledTooltip({
  content,
  label,
  children,
  side = "left",
  forceHidden = false,
}: Omit<TooltipProps, "portaled">) {
  const triggerRef = useRef<HTMLDivElement>(null);
  const [visible, setVisible] = useState(false);
  const [coords, setCoords] = useState<{ top: number; left: number } | null>(null);

  const cardClass = SIDE_CONFIG[side].card;

  const updatePosition = useCallback(() => {
    const el = triggerRef.current;
    if (!el) return;
    const rect = el.getBoundingClientRect();
    const midY = rect.top + rect.height / 2;
    if (side === "left") {
      setCoords({ top: midY, left: rect.left - 12 });
    } else {
      setCoords({ top: midY, left: rect.right + 12 });
    }
  }, [side]);

  const show = useCallback(() => {
    if (forceHidden) return;
    updatePosition();
    setVisible(true);
  }, [forceHidden, updatePosition]);

  const hide = useCallback(() => setVisible(false), []);

  const transform =
    side === "left" ? "translate(-100%, -50%)" : "translate(0, -50%)";

  return (
    <div
      ref={triggerRef}
      className="relative flex"
      onMouseEnter={show}
      onMouseLeave={hide}
      onFocus={show}
      onBlur={hide}
    >
      <div
        tabIndex={0}
        aria-label={label}
        className="flex rounded-full outline-none focus-visible:ring-2 focus-visible:ring-sky-500/60 focus-visible:ring-offset-2 focus-visible:ring-offset-transparent dark:focus-visible:ring-offset-slate-950"
      >
        {children}
      </div>
      {visible && coords && !forceHidden && typeof document !== "undefined"
        ? createPortal(
            <div
              role="tooltip"
              className="pointer-events-none fixed z-[200]"
              style={{
                top: coords.top,
                left: coords.left,
                transform,
              }}
            >
              <div className={`tooltip-card ${cardClass}`}>{content}</div>
            </div>,
            document.body,
          )
        : null}
    </div>
  );
}

export default function Tooltip({
  content,
  label,
  children,
  side = "left",
  forceHidden = false,
  portaled = false,
}: TooltipProps) {
  if (portaled) {
    return (
      <PortaledTooltip content={content} label={label} side={side} forceHidden={forceHidden}>
        {children}
      </PortaledTooltip>
    );
  }

  const config = SIDE_CONFIG[side];
  const showOnInteraction =
    "scale-[0.97] opacity-0 transition-all duration-200 ease-out group-focus-within:scale-100 group-focus-within:opacity-100 group-hover:scale-100 group-hover:opacity-100";

  return (
    <div className="group relative flex">
      <div
        tabIndex={0}
        aria-label={label}
        className="flex rounded-full outline-none focus-visible:ring-2 focus-visible:ring-sky-500/60 focus-visible:ring-offset-2 focus-visible:ring-offset-transparent dark:focus-visible:ring-offset-slate-950"
      >
        {children}
      </div>
      <div
        role="tooltip"
        className={`pointer-events-none absolute z-[100] ${config.position} ${config.enter} transition-all duration-200 ease-out ${
          forceHidden ? "scale-[0.97] opacity-0" : showOnInteraction
        }`}
      >
        <div className={`tooltip-card ${config.card}`}>{content}</div>
      </div>
    </div>
  );
}