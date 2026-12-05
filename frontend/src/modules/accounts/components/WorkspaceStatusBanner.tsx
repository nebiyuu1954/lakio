import { Archive, Clock, FlaskConical, ShieldAlert, type LucideIcon } from 'lucide-react';

import { Alert, AlertDescription, AlertTitle } from '@/core/ui/alert';
import type { WorkspaceStatus } from '@/modules/accounts/lib/lifecycle';

interface WorkspaceStatusBannerProps {
  status: WorkspaceStatus;
  suspendedReason?: string | null;
}

const STATUS_COPY: Record<
  Exclude<WorkspaceStatus, 'ACTIVE'>,
  {
    title: string;
    body: string;
    icon: LucideIcon;
    variant: 'default' | 'warning' | 'destructive';
  }
> = {
  SANDBOX: {
    title: 'Sandbox mode',
    body: 'Use lk_test_ keys to try sending safely. Submit your workspace for review to unlock live sending.',
    icon: FlaskConical,
    variant: 'warning',
  },
  PENDING_REVIEW: {
    title: 'Under review',
    body: 'Our team is reviewing your workspace. Setup and sandbox testing keep working meanwhile.',
    icon: Clock,
    variant: 'warning',
  },
  SUSPENDED: {
    title: 'Workspace suspended',
    body: 'Sending and most changes are paused. You can still revoke API keys and remove team members.',
    icon: ShieldAlert,
    variant: 'destructive',
  },
  ARCHIVED: {
    title: 'Workspace archived',
    body: 'This workspace is archived and read-only. Contact support to restore it.',
    icon: Archive,
    variant: 'default',
  },
};

export function WorkspaceStatusBanner({ status, suspendedReason }: WorkspaceStatusBannerProps) {
  if (status === 'ACTIVE') return null;
  const copy = STATUS_COPY[status];
  const Icon = copy.icon;

  return (
    <Alert variant={copy.variant} className="mb-6">
      <Icon aria-hidden="true" />
      <div>
        <AlertTitle>{copy.title}</AlertTitle>
        <AlertDescription>
          {copy.body}
          {suspendedReason ? <span className="mt-1 block">Reason: {suspendedReason}</span> : null}
        </AlertDescription>
      </div>
    </Alert>
  );
}
