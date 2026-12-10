import { Badge, type BadgeProps } from '@/core/ui/badge';
import type { DomainStatus } from '../api';

const STATUS_BADGES: Record<DomainStatus, { label: string; variant: BadgeProps['variant'] }> = {
  PENDING: { label: 'Pending', variant: 'warning' },
  VERIFIED: { label: 'Verified', variant: 'success' },
  DEGRADED: { label: 'Needs attention', variant: 'warning' },
  FAILED: { label: 'Failed', variant: 'destructive' },
};

export function DomainStatusBadge({ status }: { status: DomainStatus }) {
  const badge = STATUS_BADGES[status];
  return <Badge variant={badge.variant}>{badge.label}</Badge>;
}
