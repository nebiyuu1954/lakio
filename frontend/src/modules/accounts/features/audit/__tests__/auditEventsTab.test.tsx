import { QueryClientProvider } from '@tanstack/react-query';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { beforeEach, describe, expect, it, vi } from 'vitest';

import { createAppQueryClient } from '@/core/lib/queryClient';
import * as auditApi from '../api';
import { AuditEventsTab } from '../components/AuditEventsTab';

vi.mock('../api', async (importOriginal) => {
  const actual = await importOriginal<typeof import('../api')>();
  return {
    ...actual,
    fetchAuditEvents: vi.fn(),
  };
});

describe('AuditEventsTab', () => {
  beforeEach(() => {
    vi.resetAllMocks();
    vi.mocked(auditApi.fetchAuditEvents).mockResolvedValue({
      count: 30,
      next: '?page=2',
      previous: null,
      results: [
        {
          id: 'evt-1',
          actor_id: 'u-1',
          actor_email: 'owner@fintech.et',
          action: 'member.role_updated',
          target_type: 'WorkspaceMembership',
          target_id: 'm-1',
          metadata: {
            user_id: 'u-2',
            email: 'abel@fintech.et',
            old_role: 'DEVELOPER',
            new_role: 'ADMIN',
          },
          created_at: '2026-12-02T12:00:00Z',
        },
        {
          id: 'evt-2',
          actor_id: null,
          actor_email: null,
          action: 'api_key.create_denied',
          target_type: 'ApiKey',
          target_id: null,
          metadata: { reason: 'INSUFFICIENT_ROLE' },
          created_at: '2026-12-02T11:00:00Z',
        },
      ],
    });
  });

  it('shows each event as an action with details, and filters by group', async () => {
    const user = userEvent.setup();
    const onFiltersChange = vi.fn();

    render(
      <QueryClientProvider client={createAppQueryClient()}>
        <AuditEventsTab
          workspaceId="ws-1"
          page={1}
          pageSize={25}
          onFiltersChange={onFiltersChange}
        />
      </QueryClientProvider>,
    );

    // What happened holds only the action; who it was about sits in Details.
    expect(await screen.findByText('Changed role')).toBeInTheDocument();
    expect(screen.getAllByRole('columnheader').map((th) => th.textContent)).toEqual([
      'Timestamp',
      'Who',
      'What happened',
      'Details',
    ]);
    const roleRow = screen.getByText('Changed role').closest('tr');
    expect(roleRow).toHaveTextContent('abel@fintech.et · Developer → Admin');
    expect(roleRow).toHaveTextContent('owner@fintech.et');
    // Raw codes and model names stay out of the table text.
    expect(screen.queryByText('member.role_updated')).not.toBeInTheDocument();
    expect(screen.queryByText('WorkspaceMembership')).not.toBeInTheDocument();

    const deniedRow = screen.getByText('Tried to create an API key').closest('tr');
    expect(deniedRow).toHaveTextContent('Denied');
    expect(deniedRow).toHaveTextContent('Deleted user');

    expect(screen.getByRole('button', { name: 'All' })).toHaveAttribute('aria-pressed', 'true');
    await user.click(screen.getByRole('button', { name: 'Team' }));
    expect(onFiltersChange).toHaveBeenCalledWith({ page: 1, pageSize: 25, category: 'team' });
    await user.click(screen.getByRole('button', { name: 'Domains' }));
    expect(onFiltersChange).toHaveBeenCalledWith({ page: 1, pageSize: 25, category: 'domains' });

    await user.click(screen.getByRole('button', { name: 'Next' }));
    expect(onFiltersChange).toHaveBeenCalledWith({ page: 2, pageSize: 25, category: undefined });
  });

  it("shows an ownership transfer and the old owner's role change as one entry", async () => {
    vi.mocked(auditApi.fetchAuditEvents).mockResolvedValue({
      count: 2,
      next: null,
      previous: null,
      results: [
        {
          id: 'evt-t',
          actor_id: 'u-1',
          actor_email: 'abebe2@fintech.et',
          action: 'workspace.ownership_transferred',
          target_type: 'WorkspaceMembership',
          target_id: 'm-2',
          metadata: { from_email: 'abebe2@fintech.et', to_email: 'abebe@fintech.et' },
          created_at: '2026-12-04T12:48:00Z',
        },
        {
          id: 'evt-r',
          actor_id: 'u-1',
          actor_email: 'abebe2@fintech.et',
          action: 'member.role_updated',
          target_type: 'WorkspaceMembership',
          target_id: 'm-1',
          metadata: {
            email: 'abebe2@fintech.et',
            old_role: 'OWNER',
            new_role: 'ADMIN',
            reason: 'ownership_transferred',
          },
          created_at: '2026-12-04T12:47:59Z',
        },
      ],
    });

    render(
      <QueryClientProvider client={createAppQueryClient()}>
        <AuditEventsTab workspaceId="ws-1" page={1} pageSize={25} onFiltersChange={vi.fn()} />
      </QueryClientProvider>,
    );

    const transferRow = (await screen.findByText('Transferred ownership')).closest('tr');
    const roleRow = screen.getByText('Changed role').closest('tr');
    // Still two rows, but no line between them and the second repeats no time or person.
    expect(transferRow).not.toBe(roleRow);
    expect(transferRow).toHaveClass('border-b-0');
    expect(transferRow).toHaveTextContent('New owner: abebe@fintech.et');
    expect(roleRow).toHaveTextContent('abebe2@fintech.et · Owner → Admin');
    expect(roleRow?.cells[0]).toHaveTextContent('');
    expect(roleRow?.cells[1]).toHaveTextContent('');
    // The usual row line separates the two steps only under What happened and Details.
    expect(roleRow?.cells[1]).not.toHaveClass('border-t');
    expect(roleRow?.cells[2]).toHaveClass('border-t');
    expect(roleRow?.cells[3]).toHaveClass('border-t');
  });
});
