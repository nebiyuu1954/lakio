import { apiClient } from '@/core/api/client';
import type { components } from '@/core/api/schema';

export type WorkspaceSummary = components['schemas']['Workspace'];
export type WorkspaceCreatePayload = components['schemas']['WorkspaceCreate'];
export type WorkspaceUpdatePayload = components['schemas']['PatchedWorkspaceUpdate'];
export type WorkspaceMember = components['schemas']['WorkspaceMember'];
export type AssignableRole = components['schemas']['RoleEnum'];
export type MemberCreatedKey = components['schemas']['MemberCreatedKey'];
export type MemberRemoveResponse = components['schemas']['MemberRemoveResponse'];
export type TransferOwnershipResponse = components['schemas']['TransferOwnershipResponse'];
export type WorkspaceArchiveResponse = components['schemas']['WorkspaceArchiveResponse'];

export const workspaceKeys = {
  all: ['workspaces'] as const,
  scope: (workspaceId: string) => ['workspace', workspaceId] as const,
  detail: (workspaceId: string) => ['workspace', workspaceId, 'detail'] as const,
  members: (workspaceId: string) => ['workspace', workspaceId, 'members'] as const,
  createdKeys: (workspaceId: string, memberId: string) =>
    ['workspace', workspaceId, 'members', memberId, 'created-keys'] as const,
};

export async function fetchWorkspaces(): Promise<WorkspaceSummary[]> {
  const { data } = await apiClient.GET('/api/workspaces');
  return data ?? [];
}

export async function fetchWorkspaceDetail(workspaceId: string): Promise<WorkspaceSummary> {
  const { data } = await apiClient.GET('/api/workspaces/{workspace_id}', {
    params: { path: { workspace_id: workspaceId } },
  });
  if (!data) throw new Error('Workspace not found.');
  return data;
}

export async function createWorkspace(payload: WorkspaceCreatePayload): Promise<WorkspaceSummary> {
  const { data } = await apiClient.POST('/api/workspaces', { body: payload });
  if (!data) throw new Error('Empty response from create workspace endpoint.');
  return data;
}

export async function updateWorkspace(
  workspaceId: string,
  payload: WorkspaceUpdatePayload,
): Promise<WorkspaceSummary> {
  const { data } = await apiClient.PATCH('/api/workspaces/{workspace_id}', {
    params: { path: { workspace_id: workspaceId } },
    body: payload,
  });
  if (!data) throw new Error('Empty response from workspace update endpoint.');
  return data;
}

export async function submitWorkspaceForReview(workspaceId: string): Promise<WorkspaceSummary> {
  const { data } = await apiClient.POST('/api/workspaces/{workspace_id}/submit-review', {
    params: { path: { workspace_id: workspaceId } },
  });
  if (!data) throw new Error('Empty response from submit-review endpoint.');
  return data;
}

export async function transferWorkspaceOwnership(
  workspaceId: string,
  targetMemberId: string,
): Promise<TransferOwnershipResponse> {
  const { data } = await apiClient.POST('/api/workspaces/{workspace_id}/transfer-ownership', {
    params: { path: { workspace_id: workspaceId } },
    body: { target_member_id: targetMemberId },
  });
  if (!data) throw new Error('Empty response from transfer-ownership endpoint.');
  return data;
}

export async function archiveWorkspace(workspaceId: string): Promise<WorkspaceArchiveResponse> {
  const { data } = await apiClient.POST('/api/workspaces/{workspace_id}/archive', {
    params: { path: { workspace_id: workspaceId } },
  });
  if (!data) throw new Error('Empty response from archive workspace endpoint.');
  return data;
}

export async function fetchWorkspaceMembers(workspaceId: string): Promise<WorkspaceMember[]> {
  const { data } = await apiClient.GET('/api/workspaces/{workspace_id}/members', {
    params: { path: { workspace_id: workspaceId } },
  });
  return data ?? [];
}

export async function updateWorkspaceMemberRole(
  workspaceId: string,
  memberId: string,
  role: AssignableRole,
): Promise<WorkspaceMember> {
  const { data } = await apiClient.PATCH('/api/workspaces/{workspace_id}/members/{member_id}', {
    params: { path: { workspace_id: workspaceId, member_id: memberId } },
    body: { role },
  });
  if (!data) throw new Error('Empty response from update member role endpoint.');
  return data;
}

export async function fetchMemberCreatedKeys(
  workspaceId: string,
  memberId: string,
): Promise<MemberCreatedKey[]> {
  const { data } = await apiClient.GET(
    '/api/workspaces/{workspace_id}/members/{member_id}/created-keys',
    {
      params: { path: { workspace_id: workspaceId, member_id: memberId } },
    },
  );
  return data ?? [];
}

export async function removeWorkspaceMember(
  workspaceId: string,
  memberId: string,
  revokeKeyIds: string[],
): Promise<MemberRemoveResponse> {
  // OpenAPI 3.0 omits DELETE requestBody in drf-spectacular output; backend accepts optional revoke_key_ids.
  const { data } = await apiClient.DELETE('/api/workspaces/{workspace_id}/members/{member_id}', {
    params: { path: { workspace_id: workspaceId, member_id: memberId } },
    body: { revoke_key_ids: revokeKeyIds },
  } as never);
  if (!data) throw new Error('Empty response from remove member endpoint.');
  return data;
}
