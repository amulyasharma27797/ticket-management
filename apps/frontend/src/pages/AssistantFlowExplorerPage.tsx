import { useMemo } from "react";
import { Navigate } from "react-router-dom";

import ChaserFlowExplorer from "../components/assistant/ChaserFlowExplorer";
import PageShell from "../components/layout/PageShell";
import { useAuth } from "../hooks/useAuth";
import { isAdminUser } from "../utils/ticketPermissions";

export default function AssistantFlowExplorerPage() {
  const { user, loading } = useAuth();

  const allowed = useMemo(() => isAdminUser(user), [user]);

  if (loading) {
    return (
      <PageShell className="flex items-center justify-center p-8">
        <p className="text-sm text-slate-500 dark:text-slate-400">Loading…</p>
      </PageShell>
    );
  }

  if (!allowed) {
    return <Navigate to="/" replace />;
  }

  return (
    <PageShell scrollable className="p-4 sm:p-6">
      <ChaserFlowExplorer />
    </PageShell>
  );
}