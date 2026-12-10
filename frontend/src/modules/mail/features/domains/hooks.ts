import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';

import { addDomain, deleteDomain, domainKeys, fetchDomains, verifyDomain } from './api';

export function useDomains(workspaceId: string | undefined, enabled = true) {
  return useQuery({
    queryKey: domainKeys.all(workspaceId ?? ''),
    queryFn: () => fetchDomains(workspaceId!),
    enabled: Boolean(workspaceId) && enabled,
  });
}

export function useAddDomain(workspaceId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (name: string) => addDomain(workspaceId, name),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: domainKeys.all(workspaceId) });
    },
  });
}

export function useVerifyDomain(workspaceId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (domainId: string) => verifyDomain(workspaceId, domainId),
    onSettled: () => {
      void queryClient.invalidateQueries({ queryKey: domainKeys.all(workspaceId) });
    },
  });
}

export function useDeleteDomain(workspaceId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (domainId: string) => deleteDomain(workspaceId, domainId),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: domainKeys.all(workspaceId) });
    },
  });
}
