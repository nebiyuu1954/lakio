import { createFileRoute, Navigate } from '@tanstack/react-router';

import { ErrorBanner } from '@/core/components/ErrorBanner';
import { LoadingState } from '@/core/components/LoadingState';
import { useWorkspaces } from '../hooks';

export const Route = createFileRoute('/_auth-guard/workspaces')({
  component: WorkspaceRedirectPage,
});

function WorkspaceRedirectPage() {
  const { data: workspaces, isLoading, error } = useWorkspaces();

  if (isLoading) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <LoadingState message="Loading workspaces…" />
      </div>
    );
  }

  if (error) {
    return (
      <div className="mx-auto max-w-xl px-4 py-16">
        <ErrorBanner error={error} />
      </div>
    );
  }

  if (!workspaces || workspaces.length === 0) {
    return <Navigate to="/workspaces/new" replace />;
  }

  const lastId = localStorage.getItem('lakio_last_workspace_id');
  const preferred = workspaces.find((w) => w.id === lastId) ?? workspaces[0]!;

  return <Navigate to="/workspaces/$workspaceId" params={{ workspaceId: preferred.id }} replace />;
}
