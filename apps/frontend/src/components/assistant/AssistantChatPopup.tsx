import { useEffect, useRef, type ReactNode, type Ref } from "react";
import { createPortal } from "react-dom";
import { useLocation } from "react-router-dom";

import { useAssistantChatContext } from "../../hooks/useAssistantChatContext";
import AssistantChatPanel from "./AssistantChatPanel";

/** Floating chat panel (viewport anchor). Sidebar uses inline markup in RightSidebar. */
export default function AssistantChatPopup() {
  const { pathname } = useLocation();
  const { isOpen, close, popupAnchor } = useAssistantChatContext();
  const panelRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (pathname === "/assistant" && isOpen) {
      close();
    }
  }, [pathname, isOpen, close]);

  useEffect(() => {
    if (!isOpen || popupAnchor !== "viewport") return undefined;

    function onKeyDown(event: KeyboardEvent) {
      if (event.key === "Escape") close();
    }
    document.addEventListener("keydown", onKeyDown);
    return () => document.removeEventListener("keydown", onKeyDown);
  }, [isOpen, close, popupAnchor]);

  useEffect(() => {
    if (!isOpen || popupAnchor !== "viewport") return undefined;

    function onPointerDown(event: MouseEvent) {
      const target = event.target as Node;
      if (panelRef.current?.contains(target)) return;
      const launcher = document.querySelector("[data-assistant-launcher='true']");
      if (launcher?.contains(target)) return;
      close();
    }
    document.addEventListener("mousedown", onPointerDown);
    return () => document.removeEventListener("mousedown", onPointerDown);
  }, [isOpen, close, popupAnchor]);

  if (pathname === "/assistant" || !isOpen || popupAnchor !== "viewport") return null;

  return createPortal(
    <>
      <div
        className="fixed inset-0 z-[60] bg-slate-950/40 backdrop-blur-[2px] lg:bg-slate-950/20"
        aria-hidden
      />
      <PanelShell
        ref={panelRef}
        className="fixed bottom-24 right-4 z-[70] flex max-h-[min(32rem,70vh)] w-[min(100vw-2rem,22rem)] flex-col overflow-hidden rounded-2xl border border-slate-200/80 bg-white/95 shadow-2xl shadow-indigo-500/10 backdrop-blur-xl animate-fade-up dark:border-slate-700 dark:bg-slate-950/95 sm:bottom-28 sm:right-6 sm:w-96 xl:right-6"
        role="dialog"
        aria-label="Chaser chat"
      >
        <AssistantChatPanel compact showHeader onClose={close} />
      </PanelShell>
    </>,
    document.body,
  );
}

type PanelShellProps = {
  className?: string;
  children: ReactNode;
  ref?: Ref<HTMLDivElement>;
  role?: string;
  "aria-label"?: string;
};

function PanelShell({ className, children, ref, ...rest }: PanelShellProps) {
  return (
    <div ref={ref} className={className} {...rest}>
      {children}
    </div>
  );
}
