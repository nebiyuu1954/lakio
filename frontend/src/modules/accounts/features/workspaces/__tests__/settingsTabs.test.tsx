import { QueryClientProvider } from '@tanstack/react-query';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { toast } from 'sonner';
import { beforeEach, describe, expect, it, vi } from 'vitest';

import { createAppQueryClient } from '@/core/lib/queryClient';
import * as invitationsApi from '../../invitations/api';
import * as workspacesApi from '../api';
import { GeneralSettingsTab } from '../components/GeneralSettingsTab';
import { TeamSettingsTab } from '../components/TeamSettingsTab';

vi.mock('../api', async (importOriginal) => {
  const actual = await importOriginal<typeof import('../api')>();
  return {
    ...actual,
    fetchWorkspaceMembers: vi.fn(),
    fetchMemberCreatedKeys: vi.fn(),
    removeWorkspaceMember: vi.fn(),
    updateWorkspaceMemberRole: vi.fn(),
  };
});

vi.mock('sonner', () => ({
  toast: { success: vi.fn(), error: vi.fn() },
}));

vi.mock('../../invitations/api', async (importOriginal) => {
  const actual = await importOriginal<typeof import('../../invitations/api')>();
  return {
    ...actual,
    fetchWorkspaceInvitations: vi.fn(),
  };
});

function renderWithQuery(ui: React.ReactNode) {
  const queryClient = createAppQueryClient();
  return render(<QueryClientProvider client={queryClient}>{ui}</QueryClientProvider>);
}

const baseWorkspace: workspacesApi.WorkspaceSummary = {
  id: 'ws-1',
  name: 'AddisPay OTP',
  status: 'ACTIVE',
  suspended_reason: null,
  billing_email: 'finance@fintech.et',
  role: 'OWNER',
  member_count: 2,
  api_key_count: 1,
  created_at: '2026-12-01T00:00:00Z',
  updated_at: '2026-12-01T00:00:00Z',
};

const sampleMembers: workspacesApi.WorkspaceMember[] = [
  {
    id: 'm-owner',
    user_id: 'u-owner',
    email: 'owner@fintech.et',
    role: 'OWNER',
    last_login_at: new Date(Date.now() - 3 * 60 * 60 * 1000).toISOString(),
    created_at: '2026-12-01T00:00:00Z',
    updated_at: '2026-12-01T00:00:00Z',
  },
  {
    id: 'm-dev',
    user_id: 'u-dev',
    email: 'dev@fintech.et',
    role: 'DEVELOPER',
    last_login_at: null,
    created_at: '2026-12-01T00:00:00Z',
    updated_at: '2026-12-01T00:00:00Z',
  },
];

describe('Workspace Settings Tabs (Slice 2)', () => {
  beforeEach(() => {
    vi.resetAllMocks();
    vi.mocked(workspacesApi.fetchWorkspaceMembers).mockResolvedValue(sampleMembers);
    vi.mocked(invitationsApi.fetchWorkspaceInvitations).mockResolvedValue([]);
    vi.mocked(workspacesApi.fetchMemberCreatedKeys).mockResolvedValue([
      {
        id: 'key-1',
        name: 'Prod OTP Key',
        environment: 'LIVE',
        prefix: 'lk_live_abc123',
        scopes: ['sending_access'],
        created_at: '2026-12-01T00:00:00Z',
      },
    ]);
    vi.mocked(workspacesApi.removeWorkspaceMember).mockResolvedValue({
      removed_member_id: 'm-dev',
      revoked_key_ids: ['key-1'],
    });
  });

  it('shows Transfer Ownership and Archive strictly to OWNER, not ADMIN', () => {
    const { rerender } = renderWithQuery(
      <GeneralSettingsTab workspace={baseWorkspace} members={sampleMembers} />,
    );
    expect(screen.getByRole('button', { name: 'Transfer ownership' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Archive workspace' })).toBeInTheDocument();

    rerender(
      <QueryClientProvider client={createAppQueryClient()}>
        <GeneralSettingsTab
          workspace={{ ...baseWorkspace, role: 'ADMIN' }}
          members={sampleMembers}
        />
      </QueryClientProvider>,
    );
    expect(screen.queryByRole('button', { name: 'Transfer ownership' })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Archive workspace' })).not.toBeInTheDocument();
  });

  it('keeps member removal and created-keys revocation enabled while SUSPENDED (ADR-0011)', async () => {
    const user = userEvent.setup();
    renderWithQuery(
      <TeamSettingsTab
        workspace={{ ...baseWorkspace, status: 'SUSPENDED', suspended_reason: 'MANUAL' }}
        currentUserId="u-owner"
      />,
    );

    expect(await screen.findByText('dev@fintech.et')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Invite member' })).toBeDisabled();
    expect(screen.getByLabelText('Role for dev@fintech.et')).toBeDisabled();

    await user.click(screen.getByRole('button', { name: 'Remove dev@fintech.et' }));
    expect(await screen.findByText('Prod OTP Key')).toBeInTheDocument();

    await user.click(screen.getByRole('checkbox'));
    await user.click(screen.getByRole('button', { name: 'Remove & revoke 1 key(s)' }));

    expect(workspacesApi.removeWorkspaceMember).toHaveBeenCalledWith('ws-1', 'm-dev', ['key-1']);
  });

  it('hands the admin the Team page link after a role change', async () => {
    const user = userEvent.setup();
    vi.mocked(workspacesApi.updateWorkspaceMemberRole).mockResolvedValue({
      ...sampleMembers[1]!,
      role: 'ADMIN',
    });

    renderWithQuery(<TeamSettingsTab workspace={baseWorkspace} currentUserId="u-owner" />);

    await user.selectOptions(await screen.findByLabelText('Role for dev@fintech.et'), 'ADMIN');
    await user.click(await screen.findByRole('button', { name: 'Change role' }));

    await waitFor(() =>
      expect(workspacesApi.updateWorkspaceMemberRole).toHaveBeenCalledWith(
        'ws-1',
        'm-dev',
        'ADMIN',
      ),
    );
    expect(vi.mocked(toast.success)).toHaveBeenCalledWith(
      'Updated dev@fintech.et to ADMIN.',
      expect.objectContaining({
        description: expect.stringContaining(
          'http://localhost:3000/workspaces/ws-1/settings?tab=team&page=1&page_size=25',
        ),
      }),
    );
  });

  it('asks for confirmation before changing a role, and changes nothing on cancel', async () => {
    const user = userEvent.setup();
    renderWithQuery(<TeamSettingsTab workspace={baseWorkspace} currentUserId="u-owner" />);

    const select = await screen.findByLabelText('Role for dev@fintech.et');
    await user.selectOptions(select, 'VIEWER');

    const dialog = await screen.findByRole('dialog');
    expect(dialog).toHaveTextContent('Change dev@fintech.et from Developer to Viewer?');
    expect(dialog).toHaveTextContent('read-only delivery & sandbox logs');
    expect(workspacesApi.updateWorkspaceMemberRole).not.toHaveBeenCalled();

    await user.click(screen.getByRole('button', { name: 'Cancel' }));

    await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument());
    expect(workspacesApi.updateWorkspaceMemberRole).not.toHaveBeenCalled();
    expect(screen.getByLabelText('Role for dev@fintech.et')).toHaveValue('DEVELOPER');
  });

  it('shows when each member last signed in', async () => {
    renderWithQuery(<TeamSettingsTab workspace={baseWorkspace} currentUserId="u-owner" />);

    expect(await screen.findByRole('columnheader', { name: 'Last login' })).toBeInTheDocument();
    const ownerRow = screen.getByText('owner@fintech.et').closest('tr');
    const devRow = screen.getByText('dev@fintech.et').closest('tr');
    expect(ownerRow).toHaveTextContent('3 hours ago');
    expect(devRow).toHaveTextContent('Never');
  });
});
