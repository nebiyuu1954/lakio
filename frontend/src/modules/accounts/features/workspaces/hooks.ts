import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';

import {
  archiveWorkspace,
  type AssignableRole,
  createWorkspace,
  fetchMemberCreatedKeys,
  fetchWorkspaceDetail,
  fetchWorkspaceMembers,
  fetchWorkspaces,
  removeWorkspaceMember,
  submitWorkspaceForReview,
  transferWorkspaceOwnership,
  updateWorkspace,
  updateWorkspaceMemberRole,
  type WorkspaceCreatePayload,
  workspaceKeys,
  type WorkspaceUpdatePayload,
} from './api';

export function useWorkspaces() {
  return useQuery({
    queryKey: workspaceKeys.all,
    queryFn: fetchWorkspaces,
  });
}

export function useWorkspace(workspaceId: string | undefined) {
  return useQuery({
    queryKey: workspaceKeys.detail(workspaceId ?? ''),
    queryFn: () => fetchWorkspaceDetail(workspaceId!),
    enabled: Boolean(workspaceId),
  });
}

export function useCreateWorkspace() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (payload: WorkspaceCreatePayload) => createWorkspace(payload),
    onSuccess: (created) => {
      queryClient.setQueryData(workspaceKeys.detail(created.id), created);
      void queryClient.invalidateQueries({ queryKey: workspaceKeys.all });
    },
  });
}

export function useUpdateWorkspace(workspaceId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (payload: WorkspaceUpdatePayload) => updateWorkspace(workspaceId, payload),
    onSuccess: (updated) => {
      queryClient.setQueryData(workspaceKeys.detail(workspaceId), updated);
      void queryClient.invalidateQueries({ queryKey: workspaceKeys.all });
      void queryClient.invalidateQueries({ queryKey: workspaceKeys.scope(workspaceId) });
    },
  });
}

export function useSubmitWorkspaceReview(workspaceId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: () => submitWorkspaceForReview(workspaceId),
    onSuccess: (updated) => {
      queryClient.setQueryData(workspaceKeys.detail(workspaceId), updated);
      void queryClient.invalidateQueries({ queryKey: workspaceKeys.all });
      void queryClient.invalidateQueries({ queryKey: workspaceKeys.scope(workspaceId) });
    },
  });
}

export function useTransferOwnership(workspaceId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (targetMemberId: string) => transferWorkspaceOwnership(workspaceId, targetMemberId),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: workspaceKeys.all });
      void queryClient.invalidateQueries({ queryKey: workspaceKeys.scope(workspaceId) });
    },
  });
}

export function useArchiveWorkspace(workspaceId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: () => archiveWorkspace(workspaceId),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: workspaceKeys.all });
      void queryClient.invalidateQueries({ queryKey: workspaceKeys.scope(workspaceId) });
    },
  });
}

export function useWorkspaceMembers(workspaceId: string | undefined, enabled = true) {
  return useQuery({
    queryKey: workspaceKeys.members(workspaceId ?? ''),
    queryFn: () => fetchWorkspaceMembers(workspaceId!),
    enabled: Boolean(workspaceId) && enabled,
  });
}

export function useUpdateMemberRole(workspaceId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ memberId, role }: { memberId: string; role: AssignableRole }) =>
      updateWorkspaceMemberRole(workspaceId, memberId, role),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: workspaceKeys.scope(workspaceId) });
    },
  });
}

export function useMemberCreatedKeys(
  workspaceId: string,
  memberId: string | null,
  enabled: boolean,
) {
  return useQuery({
    queryKey: workspaceKeys.createdKeys(workspaceId, memberId ?? ''),
    queryFn: () => fetchMemberCreatedKeys(workspaceId, memberId!),
    enabled: Boolean(workspaceId && memberId && enabled),
  });
}

export function useRemoveWorkspaceMember(workspaceId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ memberId, revokeKeyIds }: { memberId: string; revokeKeyIds: string[] }) =>
      removeWorkspaceMember(workspaceId, memberId, revokeKeyIds),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: workspaceKeys.all });
      void queryClient.invalidateQueries({ queryKey: workspaceKeys.scope(workspaceId) });
    },
  });
}
