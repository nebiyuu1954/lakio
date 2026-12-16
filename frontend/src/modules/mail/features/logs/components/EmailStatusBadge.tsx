import { Badge } from '@/core/ui/badge';
import type { EmailStatus } from '../api';
import { emailStatus } from '../status';

export function EmailStatusBadge({ status }: { status: EmailStatus }) {
  const s = emailStatus(status);
  return (
    <Badge variant={s.variant} title={s.help}>
      {s.label}
    </Badge>
  );
}
