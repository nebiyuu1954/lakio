import { apiClient } from '@/core/api/client';
import type { components } from '@/core/api/schema';

export type Domain = components['schemas']['Domain'];
export type DnsRecord = components['schemas']['DnsRecord'];
export type DomainStatus = components['schemas']['DomainStatusEnum'];

export const domainKeys = {
  all: (workspaceId: string) => ['workspace', workspaceId, 'domains'] as const,
};

/** States that may send email (ADR-0016). */
export const SENDING_STATUSES: ReadonlySet<DomainStatus> = new Set(['VERIFIED', 'DEGRADED']);

export async function fetchDomains(workspaceId: string): Promise<Domain[]> {
  const { data } = await apiClient.GET('/api/workspaces/{workspace_id}/domains', {
    params: { path: { workspace_id: workspaceId } },
  });
  return data ?? [];
}

export async function addDomain(workspaceId: string, name: string): Promise<Domain> {
  const { data } = await apiClient.POST('/api/workspaces/{workspace_id}/domains', {
    params: { path: { workspace_id: workspaceId } },
    body: { name },
  });
  if (!data) throw new Error('Empty response from the add domain endpoint.');
  return data;
}

export async function verifyDomain(workspaceId: string, domainId: string): Promise<Domain> {
  const { data } = await apiClient.POST(
    '/api/workspaces/{workspace_id}/domains/{domain_id}/verify',
    { params: { path: { workspace_id: workspaceId, domain_id: domainId } } },
  );
  if (!data) throw new Error('Empty response from the verify domain endpoint.');
  return data;
}

export async function deleteDomain(workspaceId: string, domainId: string): Promise<void> {
  // The backend answers `204 No Content`, so an empty body is success.
  await apiClient.DELETE('/api/workspaces/{workspace_id}/domains/{domain_id}', {
    params: { path: { workspace_id: workspaceId, domain_id: domainId } },
  });
}
