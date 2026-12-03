import { createFileRoute, Link } from '@tanstack/react-router';
import { ArrowRight, KeyRound, Loader2, Shield, Users } from 'lucide-react';
import { toast } from 'sonner';

import { PageHeader } from '@/core/components/PageHeader';
import { PageMeta } from '@/core/components/PageMeta';
import { formatDateTime } from '@/core/lib/format';
import { Badge } from '@/core/ui/badge';
import { Button } from '@/core/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/core/ui/card';
import { isWorkspaceActionAllowed, type WorkspaceStatus } from '../../../lib/lifecycle';
import { can, type WorkspaceRole } from '../../../lib/rbac';
import { useSubmitWorkspaceReview, useWorkspace } from '../hooks';

export const Route = createFileRoute('/_auth-guard/workspaces/$workspaceId/')({
  component: OverviewPage,
});

function OverviewPage() {
  const { workspaceId } = Route.useParams();
  const { data: workspace } = useWorkspace(workspaceId);
  const submitReview = useSubmitWorkspaceReview(workspaceId);

  if (!workspace) return null;

  const role = workspace.role as WorkspaceRole;
  const status = workspace.status as WorkspaceStatus;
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

  return (
    <div className="space-y-6">
      <PageMeta title={workspace.name} />
      <PageHeader
        title={workspace.name}
        description={`Created ${formatDateTime(workspace.created_at)} · Billing contact: ${workspace.billing_email ?? 'not set'}`}
        actions={
          canSubmitReview ? (
            <Button
              type="button"
              size="sm"
              disabled={submitReview.isPending}
              onClick={() => void handleSubmitReview()}
            >
              {submitReview.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : null}
              <span>Submit for review</span>
            </Button>
          ) : null
        }
      />

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader className="pb-2">
            <CardDescription>Status</CardDescription>
            <CardTitle className="text-xl">
              <Badge variant={status === 'SUSPENDED' ? 'destructive' : 'secondary'}>{status}</Badge>
            </CardTitle>
          </CardHeader>
          <CardContent className="text-xs text-muted-foreground">
            {status === 'ACTIVE' ? 'Live SES sending enabled' : 'Sandbox & setup active'}
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-2">
            <CardDescription>Your role</CardDescription>
            <CardTitle className="flex items-center gap-2 text-xl">
              <Shield className="h-4 w-4 text-primary" />
              <span>{role}</span>
            </CardTitle>
          </CardHeader>
          <CardContent className="text-xs text-muted-foreground">Workspace-scoped RBAC</CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-2">
            <CardDescription>Team members</CardDescription>
            <CardTitle className="flex items-center gap-2 text-xl">
              <Users className="h-4 w-4 text-primary" />
              <span>{workspace.member_count}</span>
            </CardTitle>
          </CardHeader>
          <CardContent className="text-xs text-muted-foreground">Active memberships</CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-2">
            <CardDescription>API keys</CardDescription>
            <CardTitle className="flex items-center gap-2 text-xl">
              <KeyRound className="h-4 w-4 text-primary" />
              <span>{workspace.api_key_count}</span>
            </CardTitle>
          </CardHeader>
          <CardContent className="text-xs text-muted-foreground">
            lk_live_ / lk_test_ keys
          </CardContent>
        </Card>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        {can(role, 'team:manage') ? (
          <Card>
            <CardHeader>
              <CardTitle>Team & invitations</CardTitle>
              <CardDescription>
                Invite developers or accountants with least-privilege roles and review pending
                invites.
              </CardDescription>
            </CardHeader>
            <CardContent>
              <Button asChild variant="outline" size="sm">
                <Link
                  to="/workspaces/$workspaceId/settings"
                  params={{ workspaceId }}
                  search={{ tab: 'team', page: 1, page_size: 25 }}
                >
                  <span>Manage team</span>
                  <ArrowRight className="h-3.5 w-3.5" />
                </Link>
              </Button>
            </CardContent>
          </Card>
        ) : null}

        {can(role, 'audit:view') ? (
          <Card>
            <CardHeader>
              <CardTitle>Security & audit trail</CardTitle>
              <CardDescription>
                Inspect immutable workspace events across membership, invitations, and lifecycle
                changes.
              </CardDescription>
            </CardHeader>
            <CardContent>
              <Button asChild variant="outline" size="sm">
                <Link
                  to="/workspaces/$workspaceId/settings"
                  params={{ workspaceId }}
                  search={{ tab: 'audit', page: 1, page_size: 25 }}
                >
                  <span>View audit log</span>
                  <ArrowRight className="h-3.5 w-3.5" />
                </Link>
              </Button>
            </CardContent>
          </Card>
        ) : null}
      </div>
    </div>
  );
}
