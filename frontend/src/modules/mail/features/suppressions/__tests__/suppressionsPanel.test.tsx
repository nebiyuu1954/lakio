import { QueryClientProvider } from '@tanstack/react-query';
import { render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { beforeEach, describe, expect, it, vi } from 'vitest';

import { LakioApiError } from '@/core/api/errors';
import { createAppQueryClient } from '@/core/lib/queryClient';
import * as suppressionsApi from '../api';
import { SuppressionsPanel } from '../components/SuppressionsPanel';

vi.mock('../api', async (importOriginal) => {
  const actual = await importOriginal<typeof import('../api')>();
  return {
    ...actual,
    fetchSuppressions: vi.fn(),
    addSuppression: vi.fn(),
    clearSuppression: vi.fn(),
  };
});

const bounce: suppressionsApi.Suppression = {
  id: 'sup-1',
  email: 'hana@example.com',
  reason: 'bounce',
  detail: { bounce_type: 'Permanent', bounce_sub_type: 'General' },
  note: '',
  message: '11111111-1111-4111-8111-111111111111',
  created_at: '2026-12-10T09:00:00Z',
  can_clear: true,
};

const complaint: suppressionsApi.Suppression = {
  ...bounce,
  id: 'sup-2',
  email: 'sara@example.com',
  reason: 'complaint',
  detail: { feedback_type: 'abuse' },
  message: null,
  can_clear: false,
};

const filters: suppressionsApi.SuppressionFilters = { page: 1, page_size: 25 };

function renderPanel(props: Partial<React.ComponentProps<typeof SuppressionsPanel>> = {}) {
  return render(
    <QueryClientProvider client={createAppQueryClient()}>
      <SuppressionsPanel
        workspaceId="ws-1"
        filters={filters}
        onFiltersChange={vi.fn()}
        readOnlyReason={null}
        onViewEmail={vi.fn()}
        {...props}
      />
    </QueryClientProvider>,
  );
}

function row(email: string) {
  return screen.getByText(email).closest('tr')!;
}

describe('Suppressions panel', () => {
  beforeEach(() => {
    vi.resetAllMocks();
    vi.mocked(suppressionsApi.fetchSuppressions).mockResolvedValue({
      count: 2,
      results: [bounce, complaint],
    });
  });

  it('lists blocked addresses with the reason and Amazon details', async () => {
    renderPanel();

    expect(await screen.findByText('hana@example.com')).toBeInTheDocument();
    expect(within(row('hana@example.com')).getByText('Bounced')).toBeInTheDocument();
    expect(within(row('hana@example.com')).getByText('Permanent · General')).toBeInTheDocument();
    expect(within(row('sara@example.com')).getByText('Spam complaint')).toBeInTheDocument();
  });

  it('never offers to clear a spam complaint', async () => {
    renderPanel();
    await screen.findByText('sara@example.com');

    expect(within(row('sara@example.com')).queryByRole('button', { name: /Clear/ })).toBeNull();
    expect(within(row('sara@example.com')).getByText('Permanent')).toBeInTheDocument();
  });

  it('clears a bounce after confirming', async () => {
    vi.mocked(suppressionsApi.clearSuppression).mockResolvedValue();
    renderPanel();
    const user = userEvent.setup();

    await user.click(await screen.findByRole('button', { name: 'Clear hana@example.com' }));
    await user.click(screen.getByRole('button', { name: 'Clear address' }));

    expect(suppressionsApi.clearSuppression).toHaveBeenCalledWith('ws-1', 'sup-1');
  });

  it('blocks an address by hand, cleaned up before sending', async () => {
    vi.mocked(suppressionsApi.addSuppression).mockResolvedValue({
      ...bounce,
      id: 'sup-3',
      email: 'kebede@example.com',
      reason: 'manual',
    });
    renderPanel();
    const user = userEvent.setup();

    await user.click(await screen.findByRole('button', { name: 'Block an address' }));
    await user.type(screen.getByLabelText('Email address'), '  kebede@example.com ');
    await user.type(screen.getByLabelText('Note (optional)'), 'Asked to stop');
    await user.click(screen.getByRole('button', { name: 'Block address' }));

    expect(suppressionsApi.addSuppression).toHaveBeenCalledWith('ws-1', {
      email: 'kebede@example.com',
      note: 'Asked to stop',
    });
  });

  it('shows the server message when the address is already blocked', async () => {
    vi.mocked(suppressionsApi.addSuppression).mockRejectedValue(
      new LakioApiError({
        status: 409,
        code: 'ALREADY_SUPPRESSED',
        message: 'This address is already blocked.',
      }),
    );
    renderPanel();
    const user = userEvent.setup();

    await user.click(await screen.findByRole('button', { name: 'Block an address' }));
    await user.type(screen.getByLabelText('Email address'), 'hana@example.com');
    await user.click(screen.getByRole('button', { name: 'Block address' }));

    expect(await screen.findByRole('alert')).toHaveTextContent('This address is already blocked.');
  });

  it('is read-only while the workspace is suspended or archived', async () => {
    renderPanel({ readOnlyReason: 'This workspace is suspended.' });
    await screen.findByText('hana@example.com');

    expect(screen.getByRole('button', { name: 'Block an address' })).toBeDisabled();
    expect(screen.getByRole('button', { name: 'Clear hana@example.com' })).toBeDisabled();
    expect(screen.getByText('This workspace is suspended.')).toBeInTheDocument();
  });

  it('links a bounce to the email that caused it', async () => {
    const onViewEmail = vi.fn();
    renderPanel({ onViewEmail });

    await screen.findByText('hana@example.com');
    const viewEmail = within(row('hana@example.com')).getByRole('button', { name: 'View email' });
    await userEvent.setup().click(viewEmail);

    expect(onViewEmail).toHaveBeenCalledWith(bounce.message);
  });
});
