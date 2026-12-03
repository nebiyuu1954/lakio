import { apiClient } from '@/core/api/client';
import type { components } from '@/core/api/schema';

export type WorkspaceInvitation = components['schemas']['WorkspaceInvitation'];
export type InvitationCreatePayload = components['schemas']['InvitationCreate'];
export type InvitationAcceptResponse = components['schemas']['InvitationAcceptResponse'];

export const invitationKeys = {
  list: (workspaceId: string) => ['workspace', workspaceId, 'invitations'] as const,
};

export async function fetchWorkspaceInvitations(
  workspaceId: string,
): Promise<WorkspaceInvitation[]> {
  const { data } = await apiClient.GET('/api/workspaces/{workspace_id}/invitations', {
    params: { path: { workspace_id: workspaceId } },
  });
  return data ?? [];
}

export async function createWorkspaceInvitation(
  workspaceId: string,
  payload: InvitationCreatePayload,
): Promise<WorkspaceInvitation> {
  const { data } = await apiClient.POST('/api/workspaces/{workspace_id}/invitations', {
    params: { path: { workspace_id: workspaceId } },
    body: payload,
  });
  if (!data) throw new Error('Empty response from create invitation endpoint.');
  return data;
}

export async function revokeWorkspaceInvitation(
  workspaceId: string,
  invitationId: string,
): Promise<WorkspaceInvitation> {
  const { data } = await apiClient.DELETE(
    '/api/workspaces/{workspace_id}/invitations/{invitation_id}',
    {
      params: { path: { workspace_id: workspaceId, invitation_id: invitationId } },
    },
  );
  if (!data) throw new Error('Empty response from revoke invitation endpoint.');
  return data;
}

export async function acceptInvitation(token: string): Promise<InvitationAcceptResponse> {
  const { data } = await apiClient.POST('/api/invitations/accept', {
    body: { token },
  });
  if (!data) throw new Error('Empty response from accept invitation endpoint.');
  return data;
}
