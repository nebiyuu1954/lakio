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
          action: 'workspace.created',
          target_type: 'Workspace',
          target_id: 'ws-1',
          metadata: { status: 'SANDBOX' },
          created_at: '2026-12-02T12:00:00Z',
        },
      ],
    });
  });

  it('renders audit events and updates action filter & pagination', async () => {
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

    expect(await screen.findByText('workspace.created')).toBeInTheDocument();
    expect(screen.getByText('owner@fintech.et')).toBeInTheDocument();

    await user.type(screen.getByLabelText('Filter by action'), 'member.removed');
    await user.click(screen.getByRole('button', { name: 'Filter' }));

    expect(onFiltersChange).toHaveBeenCalledWith({
      page: 1,
      pageSize: 25,
      action: 'member.removed',
    });

    await user.click(screen.getByRole('button', { name: 'Next' }));
    expect(onFiltersChange).toHaveBeenCalledWith({
      page: 2,
      pageSize: 25,
      action: undefined,
    });
  });
});
