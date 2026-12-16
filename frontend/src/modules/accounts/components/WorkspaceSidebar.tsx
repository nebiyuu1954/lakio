import { Link, useLocation, useNavigate } from '@tanstack/react-router';
import {
  Check,
  ChevronDown,
  Inbox,
  LayoutDashboard,
  LogOut,
  Plus,
  ScrollText,
  Settings,
  ShieldBan,
  UserCog,
  Webhook,
  type LucideIcon,
} from 'lucide-react';

import { cn } from '@/core/lib/cn';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from '@/core/ui/dropdown-menu';
import type { WorkspaceSummary } from '../features/workspaces/api';
import type { WorkspaceStatus } from '../lib/lifecycle';
import { getWorkspaceNavSections, type WorkspaceNavKey } from '../lib/navigation';
import type { WorkspaceRole } from '../lib/rbac';

const NAV_ICONS: Record<WorkspaceNavKey, LucideIcon> = {
  dashboard: LayoutDashboard,
  logs: ScrollText,
  sandbox: Inbox,
  suppressions: ShieldBan,
  webhooks: Webhook,
};

/** Route of each clickable row; rows without a route stay "Soon". */
const NAV_ROUTES: Partial<
  Record<
    WorkspaceNavKey,
    | '/workspaces/$workspaceId'
    | '/workspaces/$workspaceId/logs'
    | '/workspaces/$workspaceId/suppressions'
  >
> = {
  dashboard: '/workspaces/$workspaceId',
  logs: '/workspaces/$workspaceId/logs',
  suppressions: '/workspaces/$workspaceId/suppressions',
};

const STATUS_DOT: Record<WorkspaceStatus, string> = {
  SANDBOX: 'bg-amber-500',
  PENDING_REVIEW: 'bg-sky-500',
  ACTIVE: 'bg-emerald-500',
  SUSPENDED: 'bg-destructive',
  ARCHIVED: 'bg-muted-foreground/50',
};

const NAV_ROW_CLASS =
  'flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition-colors';

interface WorkspaceSidebarProps {
  workspace: WorkspaceSummary;
  workspaces: WorkspaceSummary[];
  userEmail?: string | null;
  role: WorkspaceRole;
  onNavigate?: () => void;
  onLogout: () => void;
}

export function WorkspaceSidebar({
  workspace,
  workspaces,
  userEmail,
  role,
  onNavigate,
  onLogout,
}: WorkspaceSidebarProps) {
  const navigate = useNavigate();
  const location = useLocation();
  const pathname = location.pathname;

  const navSections = getWorkspaceNavSections(role);
  const sortedWorkspaces = [...workspaces].sort((a, b) => a.name.localeCompare(b.name));
  const settingsPath = `/workspaces/${workspace.id}/settings`;
  const isSettingsActive = pathname === settingsPath || pathname.startsWith(`${settingsPath}/`);

  const switchWorkspace = (workspaceId: string) => {
    onNavigate?.();
    void navigate({ to: '/workspaces/$workspaceId', params: { workspaceId } });
  };

  const createWorkspace = () => {
    onNavigate?.();
    void navigate({ to: '/workspaces/new' });
  };

  const openAccount = () => {
    onNavigate?.();
    void navigate({ to: '/account' });
  };

  const handleLogout = () => {
    onNavigate?.();
    onLogout();
  };

  return (
    <div className="flex h-full flex-col">
      <div className="flex h-16 items-center border-b px-6">
        <Link
          to="/workspaces/$workspaceId"
          params={{ workspaceId: workspace.id }}
          className="flex items-center gap-2 text-xl font-bold text-foreground"
          aria-label="Lakio dashboard"
        >
          <span className="flex h-7 w-7 items-center justify-center rounded bg-primary text-sm font-bold text-primary-foreground">
            L
          </span>
          <span>Lakio</span>
        </Link>
      </div>

      <div className="border-b p-4">
        <DropdownMenu>
          <DropdownMenuTrigger asChild>
            <button
              type="button"
              aria-label={`Switch workspace (current: ${workspace.name})`}
              className="group flex w-full items-center justify-between gap-2 rounded-lg px-3 py-2 text-left text-sm transition-colors hover:bg-accent focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
            >
              <span className="flex min-w-0 flex-1 items-center gap-2">
                <span className="flex h-8 w-8 flex-shrink-0 items-center justify-center rounded-lg bg-primary/10 text-xs font-semibold text-primary">
                  {workspace.name.charAt(0).toUpperCase()}
                </span>
                <span className="truncate font-medium text-foreground">{workspace.name}</span>
              </span>
              <ChevronDown className="h-4 w-4 flex-shrink-0 text-muted-foreground transition-transform duration-200 group-data-[state=open]:rotate-180" />
            </button>
          </DropdownMenuTrigger>
          <DropdownMenuContent
            align="start"
            className="w-[var(--radix-dropdown-menu-trigger-width)]"
          >
            {sortedWorkspaces.map((item) => {
              const status = item.status as WorkspaceStatus;
              const isActive = item.id === workspace.id;

              return (
                <DropdownMenuItem
                  key={item.id}
                  onSelect={() => switchWorkspace(item.id)}
                  className="gap-2 px-3 py-2"
                >
                  <span className="flex h-6 w-6 flex-shrink-0 items-center justify-center rounded-md bg-muted text-xs font-medium text-muted-foreground">
                    {item.name.charAt(0).toUpperCase()}
                  </span>
                  <span className="min-w-0 flex-1 truncate text-foreground">{item.name}</span>
                  <span
                    className={cn(
                      'h-1.5 w-1.5 flex-shrink-0 rounded-full',
                      STATUS_DOT[status] ?? 'bg-muted-foreground',
                    )}
                    title={status}
                    aria-hidden="true"
                  />
                  <span className="text-[10px] font-semibold uppercase tracking-wide text-muted-foreground">
                    {item.role}
                  </span>
                  {isActive ? (
                    <Check className="h-4 w-4 flex-shrink-0" />
                  ) : (
                    <span className="h-4 w-4 flex-shrink-0" aria-hidden="true" />
                  )}
                </DropdownMenuItem>
              );
            })}

            <DropdownMenuSeparator />
            <DropdownMenuItem onSelect={createWorkspace} className="gap-2 px-3 py-2">
              <Plus className="h-4 w-4" />
              <span>Create workspace</span>
            </DropdownMenuItem>
          </DropdownMenuContent>
        </DropdownMenu>
      </div>

      <nav className="flex-1 space-y-6 overflow-y-auto px-3 py-4">
        {navSections.map((section, index) => (
          <div key={section.title ?? `section-${index}`}>
            {section.title ? (
              <p className="mb-2 px-3 text-xs font-semibold uppercase tracking-wider text-muted-foreground">
                {section.title}
              </p>
            ) : null}
            <div className="space-y-1">
              {section.items.map((item) => {
                const Icon = NAV_ICONS[item.key];

                const route = NAV_ROUTES[item.key];

                if (!item.enabled || !route) {
                  return (
                    <span
                      key={item.key}
                      aria-disabled="true"
                      title={`${item.label} is coming soon`}
                      className={cn(NAV_ROW_CLASS, 'cursor-not-allowed text-muted-foreground/50')}
                    >
                      <Icon className="h-5 w-5" />
                      <span>{item.label}</span>
                      <span className="ml-auto rounded-full bg-muted px-2 py-0.5 text-[10px] font-semibold uppercase tracking-wide text-muted-foreground">
                        Soon
                      </span>
                    </span>
                  );
                }

                return (
                  <Link
                    key={item.key}
                    to={route}
                    params={{ workspaceId: workspace.id }}
                    activeOptions={{ exact: item.key === 'dashboard' }}
                    onClick={onNavigate}
                    className={cn(
                      NAV_ROW_CLASS,
                      'text-muted-foreground hover:bg-accent hover:text-accent-foreground [&.active]:bg-accent [&.active]:text-accent-foreground',
                    )}
                  >
                    <Icon className="h-5 w-5" />
                    <span>{item.label}</span>
                  </Link>
                );
              })}
            </div>
          </div>
        ))}
      </nav>

      <div className="space-y-1 border-t p-3">
        <Link
          to="/workspaces/$workspaceId/settings"
          params={{ workspaceId: workspace.id }}
          onClick={onNavigate}
          className={cn(
            NAV_ROW_CLASS,
            isSettingsActive
              ? 'bg-accent text-accent-foreground'
              : 'text-muted-foreground hover:bg-accent hover:text-accent-foreground',
          )}
        >
          <Settings className="h-5 w-5" />
          <span>Settings</span>
        </Link>

        <DropdownMenu>
          <DropdownMenuTrigger asChild>
            <button
              type="button"
              aria-label="Open account menu"
              className="group flex w-full items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium text-muted-foreground transition-colors hover:bg-accent hover:text-accent-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
            >
              <span className="flex h-5 w-5 flex-shrink-0 items-center justify-center rounded-full bg-primary text-[10px] font-semibold text-primary-foreground">
                {userEmail?.charAt(0).toUpperCase() ?? '?'}
              </span>
              <span className="flex-1 truncate text-left">Account</span>
              <ChevronDown className="h-4 w-4 flex-shrink-0 transition-transform duration-200 group-data-[state=open]:rotate-180" />
            </button>
          </DropdownMenuTrigger>
          <DropdownMenuContent
            side="top"
            align="start"
            className="w-[var(--radix-dropdown-menu-trigger-width)]"
          >
            <DropdownMenuLabel className="truncate px-3 py-2 text-xs font-normal text-muted-foreground">
              {userEmail}
            </DropdownMenuLabel>
            <DropdownMenuSeparator />
            <DropdownMenuItem onSelect={openAccount} className="gap-2 px-3 py-2">
              <UserCog className="h-4 w-4" />
              <span>Account settings</span>
            </DropdownMenuItem>
            <DropdownMenuSeparator />
            <DropdownMenuItem
              onSelect={handleLogout}
              className="gap-2 px-3 py-2 text-destructive focus:text-destructive"
            >
              <LogOut className="h-4 w-4" />
              <span>Log out</span>
            </DropdownMenuItem>
          </DropdownMenuContent>
        </DropdownMenu>
      </div>
    </div>
  );
}
