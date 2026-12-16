import type { BadgeProps } from '@/core/ui/badge';
import type { EmailEvent, EmailStatus } from './api';

/** Order and wording of the status filter and badges (status machine, ADR-0021). */
export const EMAIL_STATUSES: readonly {
  value: EmailStatus;
  label: string;
  variant: BadgeProps['variant'];
  help: string;
}[] = [
  { value: 'queued', label: 'Queued', variant: 'neutral', help: 'Waiting to be sent.' },
  { value: 'sending', label: 'Sending', variant: 'neutral', help: 'Being handed to Amazon.' },
  { value: 'sent', label: 'Sent', variant: 'secondary', help: 'Amazon accepted it.' },
  {
    value: 'delivered',
    label: 'Delivered',
    variant: 'success',
    help: "The recipient's mail server accepted it.",
  },
  {
    value: 'bounced',
    label: 'Bounced',
    variant: 'destructive',
    help: 'An address does not exist or refused it.',
  },
  {
    value: 'complained',
    label: 'Complained',
    variant: 'destructive',
    help: 'A recipient marked it as spam.',
  },
  { value: 'failed', label: 'Failed', variant: 'warning', help: 'Lakio could not send it.' },
];

export function emailStatus(value: EmailStatus) {
  return EMAIL_STATUSES.find((s) => s.value === value) ?? EMAIL_STATUSES[0]!;
}

const EVENT_LABELS: Record<EmailEvent['kind'], string> = {
  delivered: 'Delivered',
  bounced: 'Bounced',
  soft_bounced: 'Soft bounce (temporary)',
  complained: 'Marked as spam',
};

export function eventLabel(kind: EmailEvent['kind']): string {
  return EVENT_LABELS[kind];
}

/** A one-line reason from Amazon's report, when it gave one. */
export function eventReason(event: EmailEvent): string | null {
  const detail = (event.detail ?? {}) as Record<string, unknown>;
  const parts = [detail.bounce_type, detail.bounce_sub_type, detail.diagnostic_code]
    .filter((p): p is string => typeof p === 'string' && p.trim() !== '')
    .map((p) => p.trim());
  if (event.kind === 'complained' && typeof detail.feedback_type === 'string') {
    if (detail.feedback_type) parts.push(detail.feedback_type);
  }
  return parts.length ? parts.join(' · ') : null;
}
