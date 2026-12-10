import { createFileRoute, Link } from '@tanstack/react-router';
import {
  Activity,
  CheckCircle2,
  Globe,
  KeyRound,
  Loader2,
  Rocket,
  Shield,
  UserPlus,
  Users,
  type LucideIcon,
} from 'lucide-react';
import * as React from 'react';
import { toast } from 'sonner';

import { EmptyState } from '@/core/components/EmptyState';
import { PageMeta } from '@/core/components/PageMeta';
import { formatDateTime, formatRecentDateTime } from '@/core/lib/format';
import { Badge, type BadgeProps } from '@/core/ui/badge';
import { Button } from '@/core/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/core/ui/card';
import { Skeleton } from '@/core/ui/skeleton';
import { SENDING_STATUSES, useDomains } from '@/modules/mail';
import { isWorkspaceActionAllowed, type WorkspaceStatus } from '../../../lib/lifecycle';
import { can, type WorkspaceRole } from '../../../lib/rbac';
import { auditActorLabel, describeAuditEvent } from '../../audit/describe';
import { useAuditEvents } from '../../audit/hooks';
import { useSubmitWorkspaceReview, useWorkspace } from '../hooks';

export const Route = createFileRoute('/_auth-guard/workspaces/$workspaceId/')({
  component: OverviewPage,
});

const STATUS_BADGE: Record<WorkspaceStatus, { label: string; variant: BadgeProps['variant'] }> = {
  SANDBOX: { label: 'Sandbox', variant: 'warning' },
  PENDING_REVIEW: { label: 'Under review', variant: 'warning' },
  ACTIVE: { label: 'Active', variant: 'success' },
  SUSPENDED: { label: 'Suspended', variant: 'destructive' },
  ARCHIVED: { label: 'Archived', variant: 'neutral' },
};

function greeting(): string {
  const hour = new Date().getHours();
  if (hour >= 23 || hour < 5) return 'Working late';
  if (hour < 12) return 'Good morning';
  if (hour < 18) return 'Good afternoon';
  return 'Good evening';
}

function OverviewPage() {
  const { workspaceId } = Route.useParams();
  const { data: workspace } = useWorkspace(workspaceId);
  const submitReview = useSubmitWorkspaceReview(workspaceId);
  const title = React.useMemo(greeting, []);

  const role = workspace?.role as WorkspaceRole | undefined;
  const canViewAudit = can(role, 'audit:view');
  const recent = useAuditEvents(workspaceId, { page: 1, page_size: 5 }, canViewAudit);
  const canManageDomains = can(role, 'domains:manage');
  const { data: domains = [] } = useDomains(workspaceId, canManageDomains);

  if (!workspace || !role) return null;

  const status = workspace.status as WorkspaceStatus;
  const statusBadge = STATUS_BADGE[status];
  const canSubmitReview =
    status === 'SANDBOX' &&
    can(role, 'workspace:submit_review') &&
    isWorkspaceActionAllowed(status, 'general');

  const handleSubmitReview = async () => {
    try {
      await submitReview.mutateAsync();
      toast.success('Workspace submitted for review.');
    } catch (err) {
      toast.error(err instanceof Error ? err.message : 'Could not submit for review.');
    }
  };

  const stats: { name: string; value: React.ReactNode; note: string; icon: LucideIcon }[] = [
    {
      name: 'Status',
      value: <Badge variant={statusBadge.variant}>{statusBadge.label}</Badge>,
      note: status === 'ACTIVE' ? 'Live sending is on' : 'Test sending only',
      icon: Shield,
    },
    {
      name: 'Your role',
      value: <span className="capitalize">{role.toLowerCase()}</span>,
      note: 'What you can do here',
      icon: Users,
    },
    {
      name: 'Team members',
      value: workspace.member_count,
      note: 'People in this workspace',
      icon: Users,
    },
    {
      name: 'API keys',
      value: workspace.api_key_count,
      note: 'Live and test keys',
      icon: KeyRound,
    },
  ];

  const hasSendingDomain = domains.some((domain) => SENDING_STATUSES.has(domain.status));

  const steps: QuickStartStep[] = [
    ...(canManageDomains
      ? [
          {
            id: 'domain',
            title: 'Verify your domain',
            description: 'Add DNS records so email from your domain is trusted.',
            icon: Globe,
            done: hasSendingDomain,
            linkText: hasSendingDomain ? 'View domains' : 'Add domain',
            tab: 'domains' as const,
          },
        ]
      : []),
    ...(can(role, 'api_keys:list')
      ? [
          {
            id: 'api-key',
            title: 'Create an API key',
            description: 'Use a test key to try sending from your code safely.',
            icon: KeyRound,
            done: workspace.api_key_count > 0,
            linkText: workspace.api_key_count > 0 ? 'View keys' : 'Create key',
            tab: 'api-keys' as const,
          },
        ]
      : []),
    ...(can(role, 'team:manage')
      ? [
          {
            id: 'team',
            title: 'Invite your team',
            description: 'Give developers and accountants only the access they need.',
            icon: UserPlus,
            done: workspace.member_count > 1,
            linkText: 'Invite',
            tab: 'team' as const,
          },
        ]
      : []),
    ...(can(role, 'workspace:submit_review')
      ? [
          {
            id: 'go-live',
            title: 'Go live',
            description: 'Submit your workspace for review to unlock real sending.',
            icon: Rocket,
            done: status !== 'SANDBOX',
            linkText: 'Review',
            tab: 'general' as const,
          },
        ]
      : []),
  ];

  return (
    <div className="space-y-8">
      <PageMeta title={workspace.name} />

      <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div className="min-w-0">
          <h1 className="text-2xl font-bold tracking-tight text-foreground sm:text-3xl">{title}</h1>
          <p className="mt-1.5 text-sm text-muted-foreground">
            {workspace.name} · created {formatDateTime(workspace.created_at)}
          </p>
        </div>
        {canSubmitReview ? (
          <Button
            type="button"
            disabled={submitReview.isPending}
            onClick={() => void handleSubmitReview()}
          >
            {submitReview.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : null}
            <span>Submit for review</span>
          </Button>
        ) : null}
      </div>

      <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-4">
        {stats.map((stat) => {
          const Icon = stat.icon;
          return (
            <Card key={stat.name} className="h-full transition-colors hover:border-input">
              <CardHeader>
                <div className="flex items-center justify-between">
                  <CardDescription>{stat.name}</CardDescription>
                  <div className="flex h-7 w-7 items-center justify-center rounded-md border bg-muted">
                    <Icon className="h-3.5 w-3.5 text-muted-foreground" aria-hidden="true" />
                  </div>
                </div>
                <CardTitle className="text-2xl tabular-nums">{stat.value}</CardTitle>
                <p className="mt-1 text-xs text-muted-foreground">{stat.note}</p>
              </CardHeader>
            </Card>
          );
        })}
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <QuickStart workspaceId={workspaceId} steps={steps.slice(0, 3)} />

        <Card className="flex h-full flex-col">
          <CardHeader>
            <CardTitle>Recent activity</CardTitle>
            <CardDescription>The latest changes in this workspace</CardDescription>
          </CardHeader>
          <CardContent className="flex-1">
            {!canViewAudit ? (
              <EmptyState
                icon={Activity}
                title="Nothing to show yet"
                description="Sending activity will appear here once email sending launches."
                className="py-8"
              />
            ) : recent.isLoading ? (
              <div className="space-y-3">
                {[0, 1, 2].map((i) => (
                  <Skeleton key={i} className="h-10 w-full" />
                ))}
              </div>
            ) : (recent.data?.results.length ?? 0) === 0 ? (
              <EmptyState
                icon={Activity}
                title="Nothing has happened yet"
                description="Changes to your team, keys, and settings will show up here."
                className="py-8"
              />
            ) : (
              <ul className="divide-y">
                {recent.data?.results.map((event) => {
                  const description = describeAuditEvent(event);
                  return (
                    <li key={event.id} className="flex items-center gap-3 py-3">
                      <div className="flex h-8 w-8 flex-shrink-0 items-center justify-center rounded-md border bg-muted">
                        <Activity className="h-4 w-4 text-muted-foreground" aria-hidden="true" />
                      </div>
                      <div className="min-w-0 flex-1">
                        <p className="truncate text-sm font-medium text-foreground">
                          {description.summary}
                        </p>
                        <p className="truncate text-xs text-muted-foreground">
                          {[auditActorLabel(event).label, description.details]
                            .filter(Boolean)
                            .join(' · ')}
                        </p>
                      </div>
                      <span
                        className="flex-shrink-0 text-xs text-muted-foreground"
                        title={formatDateTime(event.created_at)}
                      >
                        {formatRecentDateTime(event.created_at)}
                      </span>
                    </li>
                  );
                })}
              </ul>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

interface QuickStartStep {
  id: string;
  title: string;
  description: string;
  icon: LucideIcon;
  done: boolean;
  soon?: boolean;
  linkText?: string;
  tab?: 'api-keys' | 'team' | 'general' | 'domains';
}

function QuickStart({ workspaceId, steps }: { workspaceId: string; steps: QuickStartStep[] }) {
  return (
    <Card className="flex h-full flex-col">
      <CardHeader>
        <CardTitle>Quick start</CardTitle>
      </CardHeader>
      <CardContent className="flex-1 space-y-3">
        {steps.map((step) => {
          const Icon = step.icon;
          return (
            <div
              key={step.id}
              className="flex items-start gap-4 rounded-lg border bg-muted/30 p-4 transition-colors hover:border-input hover:bg-muted/50"
            >
              <div
                className={`flex h-10 w-10 flex-shrink-0 items-center justify-center rounded-lg border ${
                  step.done ? 'border-success/25 bg-success-soft' : 'bg-card'
                }`}
              >
                <Icon
                  className={`h-5 w-5 ${step.done ? 'text-success' : 'text-muted-foreground'}`}
                  aria-hidden="true"
                />
              </div>
              <div className="min-w-0 flex-1 pt-0.5">
                <div className="mb-1 flex items-start justify-between gap-3">
                  <p className="text-sm font-semibold text-foreground">{step.title}</p>
                  {step.done ? (
                    <CheckCircle2 className="mt-0.5 h-4 w-4 flex-shrink-0 text-success" />
                  ) : null}
                </div>
                <p className="text-xs leading-relaxed text-muted-foreground">{step.description}</p>
              </div>
              {step.soon ? (
                <Button size="sm" variant="outline" disabled className="flex-shrink-0">
                  Soon
                </Button>
              ) : step.tab ? (
                <Button
                  asChild
                  size="sm"
                  variant={step.done ? 'outline' : 'default'}
                  className="flex-shrink-0"
                >
                  <Link
                    to="/workspaces/$workspaceId/settings"
                    params={{ workspaceId }}
                    search={{ tab: step.tab, page: 1, page_size: 25 }}
                  >
                    {step.linkText}
                  </Link>
                </Button>
              ) : null}
            </div>
          );
        })}
      </CardContent>
    </Card>
  );
}
