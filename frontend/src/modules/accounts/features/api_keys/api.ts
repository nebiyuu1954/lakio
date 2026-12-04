import { apiClient } from '@/core/api/client';
import type { components } from '@/core/api/schema';

export type ApiKey = components['schemas']['ApiKey'];
export type ApiKeyCreated = components['schemas']['ApiKeyCreated'];
export type ApiKeyCreatePayload = components['schemas']['ApiKeyCreate'];
export type ApiKeyEnvironment = components['schemas']['EnvironmentEnum'];
export type ApiKeyScope = components['schemas']['ScopesEnum'];

export const apiKeyKeys = {
  all: (workspaceId: string) => ['workspace', workspaceId, 'api-keys'] as const,
};

export async function fetchApiKeys(workspaceId: string): Promise<ApiKey[]> {
  const { data } = await apiClient.GET('/api/workspaces/{workspace_id}/api-keys', {
    params: { path: { workspace_id: workspaceId } },
  });
  return data ?? [];
}

export async function createApiKey(
  workspaceId: string,
  payload: ApiKeyCreatePayload,
): Promise<ApiKeyCreated> {
  const { data } = await apiClient.POST('/api/workspaces/{workspace_id}/api-keys', {
    params: { path: { workspace_id: workspaceId } },
    body: payload,
  });
  if (!data) throw new Error('Empty response from create API key endpoint.');
  return data;
}

export async function revokeApiKey(workspaceId: string, keyId: string): Promise<void> {
  // The backend answers `204 No Content`, so an empty body is success, not failure.
  await apiClient.DELETE('/api/workspaces/{workspace_id}/api-keys/{key_id}', {
    params: { path: { workspace_id: workspaceId, key_id: keyId } },
  });
}
