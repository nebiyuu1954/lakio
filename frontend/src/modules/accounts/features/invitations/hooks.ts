import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';

import { workspaceKeys } from '../workspaces/api';
import {
  acceptInvitation,
  createWorkspaceInvitation,
  fetchWorkspaceInvitations,
  type InvitationCreatePayload,
  invitationKeys,
  revokeWorkspaceInvitation,
} from './api';

export function useWorkspaceInvitations(workspaceId: string | undefined, enabled = true) {
  return useQuery({
    queryKey: invitationKeys.list(workspaceId ?? ''),
    queryFn: () => fetchWorkspaceInvitations(workspaceId!),
    enabled: Boolean(workspaceId) && enabled,
  });
}

export function useCreateInvitation(workspaceId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (payload: InvitationCreatePayload) =>
      createWorkspaceInvitation(workspaceId, payload),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: workspaceKeys.scope(workspaceId) });
    },
  });
}

export function useRevokeInvitation(workspaceId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (invitationId: string) => revokeWorkspaceInvitation(workspaceId, invitationId),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: workspaceKeys.scope(workspaceId) });
    },
  });
}

export function useAcceptInvitation() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (token: string) => acceptInvitation(token),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: workspaceKeys.all });
    },
  });
}
