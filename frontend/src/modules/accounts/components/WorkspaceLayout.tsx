import { createFileRoute, Link, Outlet, useNavigate } from '@tanstack/react-router';
import { History, LayoutDashboard, LogOut, Menu, Settings, UserCog, Users } from 'lucide-react';
import { useEffect, useState } from 'react';

import { ErrorBanner } from '@/core/components/ErrorBanner';
import { LoadingState } from '@/core/components/LoadingState';
import { Button } from '@/core/ui/button';
import { useCurrentUser, useLogout } from '../features/auth/hooks';
import { useWorkspace, useWorkspaces } from '../features/workspaces/hooks';
import { can, type WorkspaceRole } from '../lib/rbac';
import type { WorkspaceStatus } from '../lib/lifecycle';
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
    <div className="flex h-full flex-col">
      <div className="flex h-16 items-center justify-between border-b px-6">
        <Link to="/" className="flex items-center gap-2 font-semibold text-foreground">
          <span className="flex h-7 w-7 items-center justify-center rounded bg-primary text-xs font-bold text-primary-foreground">
            L
          </span>
          <span>Lakio</span>
        </Link>
      </div>

      <div className="space-y-2 border-b p-4">
        <label className="sr-only" htmlFor="workspace-switcher">
          Active workspace
        </label>
        <select
          id="workspace-switcher"
          value={workspace.id}
          onChange={(e) => {
            setMobileOpen(false);
            void navigate({
              to: '/workspaces/$workspaceId',
              params: { workspaceId: e.target.value },
            });
          }}
          className="h-9 w-full rounded-md border border-input bg-background px-3 text-sm font-medium focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
        >
          {workspaces.map((ws) => (
            <option key={ws.id} value={ws.id}>
              {ws.name} ({ws.role})
            </option>
          ))}
        </select>
        <Link
          to="/workspaces/new"
          onClick={() => setMobileOpen(false)}
          className="block px-1 text-xs font-medium text-primary hover:underline"
        >
          + New workspace
        </Link>
      </div>

      <nav className="flex-1 space-y-1 overflow-y-auto px-3 py-4">
        <Link
          to="/workspaces/$workspaceId"
          params={{ workspaceId }}
          onClick={() => setMobileOpen(false)}
          className="flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium text-muted-foreground hover:bg-accent hover:text-accent-foreground [&.active]:bg-accent [&.active]:text-accent-foreground"
          activeOptions={{ exact: true }}
        >
          <LayoutDashboard className="h-4 w-4" />
          Dashboard
        </Link>
        {can(role, 'team:manage') ? (
          <Link
            to="/workspaces/$workspaceId/settings"
            params={{ workspaceId }}
            search={{ tab: 'team', page: 1, page_size: 25 }}
            onClick={() => setMobileOpen(false)}
            className="flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium text-muted-foreground hover:bg-accent hover:text-accent-foreground [&.active]:bg-accent [&.active]:text-accent-foreground"
          >
            <Users className="h-4 w-4" />
            Team & Invites
          </Link>
        ) : null}
        {can(role, 'audit:view') ? (
          <Link
            to="/workspaces/$workspaceId/settings"
            params={{ workspaceId }}
            search={{ tab: 'audit', page: 1, page_size: 25 }}
            onClick={() => setMobileOpen(false)}
            className="flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium text-muted-foreground hover:bg-accent hover:text-accent-foreground [&.active]:bg-accent [&.active]:text-accent-foreground"
          >
            <History className="h-4 w-4" />
            Audit Trail
          </Link>
        ) : null}
        <Link
          to="/workspaces/$workspaceId/settings"
          params={{ workspaceId }}
          search={{ tab: 'general', page: 1, page_size: 25 }}
          onClick={() => setMobileOpen(false)}
          className="flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium text-muted-foreground hover:bg-accent hover:text-accent-foreground [&.active]:bg-accent [&.active]:text-accent-foreground"
        >
          <Settings className="h-4 w-4" />
          Settings
        </Link>
      </nav>

      <div className="space-y-1 border-t p-3">
        <div className="px-3 py-1 text-xs text-muted-foreground truncate">{user?.email}</div>
        <Link
          to="/account"
          onClick={() => setMobileOpen(false)}
          className="flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium text-muted-foreground hover:bg-accent hover:text-accent-foreground"
        >
          <UserCog className="h-4 w-4" />
          Account settings
        </Link>
        <button
          type="button"
          onClick={() => void handleLogout()}
          className="flex w-full items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium text-destructive hover:bg-destructive/10 cursor-pointer"
        >
          <LogOut className="h-4 w-4" />
          Log out
        </button>
      </div>
    </div>
  );

  return (
    <div className="flex h-screen bg-muted/30">
      <aside className="hidden w-64 border-r bg-card lg:block">{sidebar}</aside>

      {mobileOpen ? (
        <div
          className="fixed inset-0 z-40 bg-black/50 lg:hidden"
          onClick={() => setMobileOpen(false)}
        />
      ) : null}
      <aside
        className={`fixed inset-y-0 left-0 z-50 w-64 border-r bg-card transition-transform lg:hidden ${
          mobileOpen ? 'translate-x-0' : '-translate-x-full'
        }`}
      >
        {sidebar}
      </aside>

      <div className="flex flex-1 flex-col overflow-hidden">
        <header className="flex h-16 items-center gap-3 border-b bg-card px-4 lg:hidden">
          <Button
            type="button"
            variant="ghost"
            size="icon"
            onClick={() => setMobileOpen(true)}
            aria-label="Open menu"
          >
            <Menu className="h-5 w-5" />
          </Button>
          <span className="font-semibold">{workspace.name}</span>
        </header>

        <main className="flex-1 overflow-y-auto">
          <div className="mx-auto max-w-6xl px-4 py-6 sm:px-6 lg:px-8">
            <WorkspaceStatusBanner status={status} suspendedReason={workspace.suspended_reason} />
            <Outlet />
          </div>
        </main>
      </div>
    </div>
  );
}
