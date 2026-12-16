import { apiClient } from '@/core/api/client';
import type { components } from '@/core/api/schema';

export type Suppression = components['schemas']['Suppression'];
export type SuppressionReason = components['schemas']['ReasonEnum'];
export type PaginatedSuppressionList = components['schemas']['PaginatedSuppressionList'];

export interface SuppressionFilters {
  page: number;
  page_size: number;
  reason?: SuppressionReason;
  search?: string;
}

export const suppressionKeys = {
  all: (workspaceId: string) => ['workspace', workspaceId, 'suppressions'] as const,
  list: (workspaceId: string, filters: SuppressionFilters) =>
    ['workspace', workspaceId, 'suppressions', filters] as const,
};

export async function fetchSuppressions(
  workspaceId: string,
  filters: SuppressionFilters,
): Promise<PaginatedSuppressionList> {
  const { data } = await apiClient.GET('/api/workspaces/{workspace_id}/suppressions', {
    params: {
      path: { workspace_id: workspaceId },
      query: {
        page: filters.page,
        page_size: filters.page_size,
        reason: filters.reason || undefined,
        search: filters.search || undefined,
      },
    },
  });
  return data ?? { count: 0, results: [] };
}

export async function addSuppression(
  workspaceId: string,
  body: { email: string; note: string },
): Promise<Suppression> {
  const { data } = await apiClient.POST('/api/workspaces/{workspace_id}/suppressions', {
    params: { path: { workspace_id: workspaceId } },
    body,
  });
  if (!data) throw new Error('Empty response from the add suppression endpoint.');
  return data;
}

export async function clearSuppression(workspaceId: string, suppressionId: string): Promise<void> {
  // The backend answers `204 No Content`, so an empty body is success.
  await apiClient.DELETE('/api/workspaces/{workspace_id}/suppressions/{suppression_id}', {
    params: { path: { workspace_id: workspaceId, suppression_id: suppressionId } },
  });
}
