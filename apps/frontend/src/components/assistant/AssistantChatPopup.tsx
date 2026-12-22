import { useEffect, useRef, type ReactNode, type Ref } from "react";
import { createPortal } from "react-dom";
import { useLocation, useNavigate } from "react-router-dom";

import type { AssistantPopupAnchor } from "../../context/assistantChatContext";
import { useAssistantChatContext } from "../../hooks/useAssistantChatContext";
import AssistantChatPanel from "./AssistantChatPanel";

/** Floating chat panel (viewport anchor). Sidebar panel lives in RightSidebar. */
type OpenAssistantLocationState = {
  openAssistant?: AssistantPopupAnchor;
};

export default function AssistantChatPopup() {
  const location = useLocation();
  const navigate = useNavigate();
  const { pathname } = location;
  const { isOpen, close, popupAnchor, open } = useAssistantChatContext();
  const panelRef = useRef<HTMLDivElement | null>(null);
  const prevPathnameRef = useRef(pathname);

  useEffect(() => {
    const pending = (location.state as OpenAssistantLocationState | null)?.openAssistant;
    if (pending && pathname !== "/assistant") {
      open(pending);
      navigate(
        { pathname: location.pathname, search: location.search, hash: location.hash },
        { replace: true, state: null },
      );
    }
  }, [location, navigate, open, pathname]);

  useEffect(() => {
    const enteredAssistant =
      pathname === "/assistant" && prevPathnameRef.current !== "/assistant";
    prevPathnameRef.current = pathname;
    if (enteredAssistant && isOpen) {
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
        className="fixed inset-x-0 bottom-0 z-[70] flex max-h-[min(92dvh,100%)] flex-col overflow-hidden rounded-t-2xl border border-slate-200/80 bg-white/95 shadow-2xl shadow-indigo-500/10 backdrop-blur-xl animate-fade-up dark:border-slate-700 dark:bg-slate-950/95 max-sm:rounded-b-none sm:inset-x-auto sm:bottom-28 sm:right-6 sm:left-auto sm:h-[min(32rem,70vh)] sm:max-h-[70vh] sm:w-[min(100vw-2rem,24rem)] sm:rounded-2xl lg:w-96"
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