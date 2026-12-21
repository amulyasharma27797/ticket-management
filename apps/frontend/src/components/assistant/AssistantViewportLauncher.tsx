import { useLocation } from "react-router-dom";

import { useAssistantChatContext } from "../../hooks/useAssistantChatContext";
import AssistantLauncherButton from "./AssistantLauncherButton";

/** Floating assistant button when the right rail is hidden or off-dashboard. */
export default function AssistantViewportLauncher() {
  const { pathname } = useLocation();
  const { isOpen, popupAnchor, toggle } = useAssistantChatContext();
  const onDashboard = pathname === "/";
  const onAssistantPage = pathname === "/assistant";
  const viewportActive = isOpen && popupAnchor === "viewport";

  if (onAssistantPage || viewportActive) {
    return null;
  }

  if (onDashboard) {
    return (
      <div className="pointer-events-none fixed bottom-6 right-4 z-50 xl:hidden">
        <div className="pointer-events-auto" data-assistant-launcher="true">
          <AssistantLauncherButton active={viewportActive} onClick={() => toggle("viewport")} />
        </div>
      </div>
    );
  }

  return (
    <div className="pointer-events-none fixed bottom-6 right-4 z-50 sm:bottom-8 sm:right-6">
      <div className="pointer-events-auto" data-assistant-launcher="true">
        <AssistantLauncherButton active={viewportActive} onClick={() => toggle("viewport")} />
      </div>
    </div>
  );
}
