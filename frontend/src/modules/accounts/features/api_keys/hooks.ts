import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';

import {
  type ApiKeyCreatePayload,
  apiKeyKeys,
  createApiKey,
  fetchApiKeys,
  revokeApiKey,
} from './api';
import { workspaceKeys } from '../workspaces/api';

export function useApiKeys(workspaceId: string | undefined, enabled = true) {
  return useQuery({
    queryKey: apiKeyKeys.all(workspaceId ?? ''),
    queryFn: () => fetchApiKeys(workspaceId!),
    enabled: Boolean(workspaceId) && enabled,
  });
}

export function useCreateApiKey(workspaceId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (payload: ApiKeyCreatePayload) => createApiKey(workspaceId, payload),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: apiKeyKeys.all(workspaceId) });
      // `api_key_count` lives on the workspace, so refresh both cached shapes.
      void queryClient.invalidateQueries({ queryKey: workspaceKeys.detail(workspaceId) });
      void queryClient.invalidateQueries({ queryKey: workspaceKeys.all });
    },
  });
}

export function useRevokeApiKey(workspaceId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (keyId: string) => revokeApiKey(workspaceId, keyId),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: apiKeyKeys.all(workspaceId) });
      void queryClient.invalidateQueries({ queryKey: workspaceKeys.detail(workspaceId) });
      void queryClient.invalidateQueries({ queryKey: workspaceKeys.all });
    },
  });
}
