import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query';

import {
  addSuppression,
  clearSuppression,
  fetchSuppressions,
  type SuppressionFilters,
  suppressionKeys,
} from './api';

export function useSuppressions(workspaceId: string, filters: SuppressionFilters) {
  return useQuery({
    queryKey: suppressionKeys.list(workspaceId, filters),
    queryFn: () => fetchSuppressions(workspaceId, filters),
    placeholderData: keepPreviousData,
  });
}

export function useAddSuppression(workspaceId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (body: { email: string; note: string }) => addSuppression(workspaceId, body),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: suppressionKeys.all(workspaceId) });
    },
  });
}

export function useClearSuppression(workspaceId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (suppressionId: string) => clearSuppression(workspaceId, suppressionId),
    onSettled: () => {
      void queryClient.invalidateQueries({ queryKey: suppressionKeys.all(workspaceId) });
    },
  });
}
