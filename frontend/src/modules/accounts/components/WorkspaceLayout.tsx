import { createFileRoute, Link, Outlet, useNavigate } from '@tanstack/react-router';
import { Menu } from 'lucide-react';
import { useEffect, useState } from 'react';

import { ErrorBanner } from '@/core/components/ErrorBanner';
import { LoadingState } from '@/core/components/LoadingState';
import { Button } from '@/core/ui/button';
import { useCurrentUser, useLogout } from '../features/auth/hooks';
import { useWorkspace, useWorkspaces } from '../features/workspaces/hooks';
import type { WorkspaceStatus } from '../lib/lifecycle';
import type { WorkspaceRole } from '../lib/rbac';
import { WorkspaceSidebar } from './WorkspaceSidebar';
import { WorkspaceStatusBanner } from './WorkspaceStatusBanner';

export const Route = createFileRoute('/_auth-guard/workspaces/$workspaceId')({
  component: WorkspaceLayout,
});

function WorkspaceLayout() {
  const { workspaceId } = Route.useParams();
  const navigate = useNavigate();
  const [mobileOpen, setMobileOpen] = useState(false);

  const { data: user } = useCurrentUser();
  const { data: workspaces = [] } = useWorkspaces();
  const { data: workspace, isLoading, error } = useWorkspace(workspaceId);
  const logout = useLogout();

  useEffect(() => {
    if (workspace?.id) {
      localStorage.setItem('lakio_last_workspace_id', workspace.id);
    }
  }, [workspace?.id]);

  if (isLoading) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <LoadingState message="Loading workspace…" />
      </div>
    );
  }

  if (error || !workspace) {
    return (
      <div className="mx-auto max-w-xl px-4 py-16 space-y-4">
        <ErrorBanner error={error} fallbackMessage="Workspace not found." />
        <Button asChild variant="outline">
          <Link to="/workspaces">Back to workspaces</Link>
        </Button>
      </div>
    );
  }

  const role = workspace.role as WorkspaceRole;
  const status = workspace.status as WorkspaceStatus;

  const handleLogout = async () => {
    await logout.mutateAsync();
    await navigate({ to: '/login', search: { redirect: undefined } });
  };

  const sidebar = (
    <WorkspaceSidebar
      workspace={workspace}
      workspaces={workspaces}
      userEmail={user?.email}
      role={role}
      onNavigate={() => setMobileOpen(false)}
      onLogout={() => void handleLogout()}
    />
  );

  return (
    <div className="flex h-screen bg-muted/30">
      <aside className="hidden w-64 border-r bg-card lg:block">{sidebar}</aside>

      {mobileOpen ? (
        <div
          className="fixed inset-0 z-40 bg-black/50 lg:hidden"
          onClick={() => setMobileOpen(false)}
          aria-hidden="true"
        />
      ) : null}
      <aside
        className={`fixed inset-y-0 left-0 z-50 w-64 border-r bg-card transition-transform duration-300 ease-in-out lg:hidden ${
          mobileOpen ? 'translate-x-0' : '-translate-x-full'
        }`}
        aria-hidden={!mobileOpen}
        inert={!mobileOpen}
      >
        {sidebar}
      </aside>

      <div className="flex flex-1 flex-col overflow-hidden">
        <header className="flex h-16 items-center gap-4 border-b bg-card px-4 lg:hidden">
          <Button
            type="button"
            variant="ghost"
            size="icon"
            onClick={() => setMobileOpen(true)}
            aria-label="Open menu"
          >
            <Menu className="h-5 w-5" />
          </Button>
          <span className="flex items-center gap-2 text-lg font-bold text-foreground">
            <span className="flex h-6 w-6 items-center justify-center rounded bg-primary text-xs font-bold text-primary-foreground">
              L
            </span>
            Lakio
          </span>
        </header>

        <main className="flex-1 overflow-y-auto">
          <div className="mx-auto max-w-7xl px-4 py-4 sm:px-6 sm:py-6 lg:px-8 lg:py-8">
            <WorkspaceStatusBanner status={status} suspendedReason={workspace.suspended_reason} />
            <Outlet />
          </div>
        </main>
      </div>
    </div>
  );
}
