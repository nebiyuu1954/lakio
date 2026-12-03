import { Badge } from '@/core/ui/badge';
import type { WorkspaceStatus } from '@/modules/accounts/lib/lifecycle';

interface WorkspaceStatusBannerProps {
  status: WorkspaceStatus;
  suspendedReason?: string | null;
}

const STATUS_COPY: Record<
  Exclude<WorkspaceStatus, 'ACTIVE'>,
  { title: string; body: string; variant: 'secondary' | 'destructive' | 'outline' }
> = {
  SANDBOX: {
    title: 'Sandbox mode',
    body: 'Use lk_test_ keys to inspect emails in the Sandbox Inbox. Submit your workspace for review to unlock live Amazon SES sending.',
    variant: 'secondary',
  },
  PENDING_REVIEW: {
    title: 'Pending review',
    body: 'Your workspace is under staff verification. Dashboard setup and lk_test_ Sandbox testing remain enabled.',
    variant: 'outline',
  },
  SUSPENDED: {
    title: 'Workspace suspended',
    body: 'General writes and sending are paused. You may still revoke API keys, remove team members, or upload a payment receipt.',
    variant: 'destructive',
  },
  ARCHIVED: {
    title: 'Workspace archived',
    body: 'This workspace is archived and read-only. Contact platform support to restore it.',
    variant: 'outline',
  },
};

export function WorkspaceStatusBanner({ status, suspendedReason }: WorkspaceStatusBannerProps) {
  if (status === 'ACTIVE') return null;
  const copy = STATUS_COPY[status];

  return (
    <div
      role="status"
      className="mb-6 flex flex-col gap-2 rounded-lg border bg-card px-4 py-3 text-sm sm:flex-row sm:items-center sm:justify-between"
    >
      <div className="space-y-0.5">
        <div className="flex items-center gap-2">
          <Badge variant={copy.variant}>{copy.title}</Badge>
          {suspendedReason ? (
            <span className="font-mono text-xs text-muted-foreground">{suspendedReason}</span>
          ) : null}
        </div>
        <p className="text-muted-foreground">{copy.body}</p>
      </div>
    </div>
  );
}
