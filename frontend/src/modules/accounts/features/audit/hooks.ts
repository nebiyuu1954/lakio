import { useQuery } from '@tanstack/react-query';

import { type AuditEventFilters, auditKeys, fetchAuditEvents } from './api';

export function useAuditEvents(
  workspaceId: string | undefined,
  filters: AuditEventFilters,
  enabled = true,
) {
  return useQuery({
    queryKey: auditKeys.list(workspaceId ?? '', filters),
    queryFn: () => fetchAuditEvents(workspaceId!, filters),
    enabled: Boolean(workspaceId) && enabled,
  });
}
