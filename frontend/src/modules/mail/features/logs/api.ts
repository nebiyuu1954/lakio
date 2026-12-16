import { apiClient } from '@/core/api/client';
import type { components } from '@/core/api/schema';

export type EmailListItem = components['schemas']['EmailListItem'];
export type EmailDetail = components['schemas']['EmailDetail'];
export type EmailEvent = components['schemas']['EmailEvent'];
export type EmailStatus = components['schemas']['StatusEnum'];
export type PaginatedEmailList = components['schemas']['PaginatedEmailListItemList'];

export interface EmailFilters {
  page: number;
  page_size: number;
  status?: EmailStatus;
  search?: string;
}

export const emailKeys = {
  list: (workspaceId: string, filters: EmailFilters) =>
    ['workspace', workspaceId, 'emails', filters] as const,
  detail: (workspaceId: string, emailId: string) =>
    ['workspace', workspaceId, 'emails', 'detail', emailId] as const,
};

export async function fetchEmails(
  workspaceId: string,
  filters: EmailFilters,
): Promise<PaginatedEmailList> {
  const { data } = await apiClient.GET('/api/workspaces/{workspace_id}/messages', {
    params: {
      path: { workspace_id: workspaceId },
      query: {
        page: filters.page,
        page_size: filters.page_size,
        status: filters.status || undefined,
        search: filters.search || undefined,
      },
    },
  });
  return data ?? { count: 0, results: [] };
}

export async function fetchEmail(workspaceId: string, emailId: string): Promise<EmailDetail> {
  const { data } = await apiClient.GET('/api/workspaces/{workspace_id}/messages/{message_id}', {
    params: { path: { workspace_id: workspaceId, message_id: emailId } },
  });
  if (!data) throw new Error('Empty response from the email endpoint.');
  return data;
}
