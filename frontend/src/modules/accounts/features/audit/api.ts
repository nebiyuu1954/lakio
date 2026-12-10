import { apiClient } from '@/core/api/client';
import type { components } from '@/core/api/schema';

export type AuditEvent = components['schemas']['AuditEvent'];
export type PaginatedAuditEventList = components['schemas']['PaginatedAuditEventList'];

export interface AuditEventFilters {
  page: number;
  page_size: number;
  action?: string;
  target_type?: string;
  category?: 'team' | 'api_keys' | 'invitations' | 'workspace' | 'domains';
}

export const auditKeys = {
  list: (workspaceId: string, filters: AuditEventFilters) =>
    ['workspace', workspaceId, 'audit-events', filters] as const,
};

export async function fetchAuditEvents(
  workspaceId: string,
  filters: AuditEventFilters,
): Promise<PaginatedAuditEventList> {
  const { data } = await apiClient.GET('/api/workspaces/{workspace_id}/audit-events', {
    params: {
      path: { workspace_id: workspaceId },
      query: {
        page: filters.page,
        page_size: filters.page_size,
        action: filters.action || undefined,
        target_type: filters.target_type || undefined,
        category: filters.category || undefined,
      },
    },
  });
  return data ?? { count: 0, results: [] };
}
