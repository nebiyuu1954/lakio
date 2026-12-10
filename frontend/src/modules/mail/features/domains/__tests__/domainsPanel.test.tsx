import { QueryClientProvider } from '@tanstack/react-query';
import { render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { beforeEach, describe, expect, it, vi } from 'vitest';

import { LakioApiError } from '@/core/api/errors';
import { createAppQueryClient } from '@/core/lib/queryClient';
import type { WorkspaceRole, WorkspaceStatus } from '@/modules/accounts';
import * as domainsApi from '../api';
import { DomainsPanel } from '../components/DomainsPanel';

vi.mock('../api', async (importOriginal) => {
  const actual = await importOriginal<typeof import('../api')>();
  return {
    ...actual,
    fetchDomains: vi.fn(),
    addDomain: vi.fn(),
    verifyDomain: vi.fn(),
    deleteDomain: vi.fn(),
  };
});

const pendingDomain: domainsApi.Domain = {
  id: 'dom-1',
  name: 'mail.addispay.et',
  status: 'PENDING',
  created_at: '2026-12-08T09:00:00Z',
  verified_at: null,
  last_checked_at: null,
  records: [
    {
      purpose: 'dkim',
      required: true,
      type: 'CNAME',
      name: 'abc123._domainkey.mail.addispay.et',
      value: 'abc123.dkim.amazonses.com',
    },
    {
      purpose: 'dmarc',
      required: false,
      type: 'TXT',
      name: '_dmarc.mail.addispay.et',
      value: 'v=DMARC1; p=none;',
    },
  ],
};

const verifiedDomain: domainsApi.Domain = {
  ...pendingDomain,
  status: 'VERIFIED',
  verified_at: '2026-12-08T10:00:00Z',
  last_checked_at: '2026-12-08T10:00:00Z',
};

function renderPanel(role: WorkspaceRole = 'OWNER', status: WorkspaceStatus = 'ACTIVE') {
  const queryClient = createAppQueryClient();
  return render(
    <QueryClientProvider client={queryClient}>
      <DomainsPanel workspaceId="ws-1" role={role} status={status} />
    </QueryClientProvider>,
  );
}

describe('Domains panel', () => {
  beforeEach(() => {
    vi.resetAllMocks();
    vi.mocked(domainsApi.fetchDomains).mockResolvedValue([pendingDomain]);
  });

  it('shows a pending domain with its records, marking DKIM required and DMARC recommended', async () => {
    renderPanel();

    expect(await screen.findByText('mail.addispay.et')).toBeInTheDocument();
    expect(screen.getByText('Pending')).toBeInTheDocument();
    const records = within(screen.getByRole('list', { name: 'DNS records' })).getAllByRole(
      'listitem',
    );
    expect(records).toHaveLength(2);
    expect(within(records[0]!).getByText('abc123.dkim.amazonses.com')).toBeInTheDocument();
    expect(within(records[0]!).getByText('Required')).toBeInTheDocument();
    expect(within(records[1]!).getByText('Recommended')).toBeInTheDocument();
  });

  it('folds the records away once a domain is verified', async () => {
    vi.mocked(domainsApi.fetchDomains).mockResolvedValue([verifiedDomain]);
    renderPanel();

    expect(await screen.findByText('Verified')).toBeInTheDocument();
    expect(screen.queryByRole('list', { name: 'DNS records' })).not.toBeInTheDocument();
    await userEvent.click(screen.getByRole('button', { name: 'Show DNS records' }));
    expect(screen.getByRole('list', { name: 'DNS records' })).toBeInTheDocument();
  });

  it('shows an empty state when there are no domains', async () => {
    vi.mocked(domainsApi.fetchDomains).mockResolvedValue([]);
    renderPanel();

    expect(await screen.findByText('No domains yet')).toBeInTheDocument();
  });

  it('adds a domain with the trimmed name', async () => {
    vi.mocked(domainsApi.addDomain).mockResolvedValue(pendingDomain);
    renderPanel();

    await userEvent.type(screen.getByLabelText('Domain'), '  mail.addispay.et ');
    await userEvent.click(screen.getByRole('button', { name: 'Add domain' }));

    expect(domainsApi.addDomain).toHaveBeenCalledWith('ws-1', 'mail.addispay.et');
  });

  it('catches a pasted web address before calling the server', async () => {
    renderPanel();

    await userEvent.type(screen.getByLabelText('Domain'), 'https://addispay.et/');
    await userEvent.click(screen.getByRole('button', { name: 'Add domain' }));

    expect(await screen.findByText(/without https:\/\/ or a path/)).toBeInTheDocument();
    expect(domainsApi.addDomain).not.toHaveBeenCalled();
  });

  it("shows the server's refusal when another workspace holds the name", async () => {
    vi.mocked(domainsApi.addDomain).mockRejectedValue(
      new LakioApiError({
        status: 409,
        code: 'DOMAIN_UNAVAILABLE',
        message: 'This domain cannot be added right now.',
      }),
    );
    renderPanel();

    await userEvent.type(screen.getByLabelText('Domain'), 'mail.taken.et');
    await userEvent.click(screen.getByRole('button', { name: 'Add domain' }));

    expect(await screen.findByRole('alert')).toHaveTextContent(
      'This domain cannot be added right now.',
    );
  });

  it('puts a field error from the server under the domain box', async () => {
    vi.mocked(domainsApi.addDomain).mockRejectedValue(
      new LakioApiError({
        status: 400,
        code: 'VALIDATION_ERROR',
        message: 'Invalid input.',
        details: { name: ['This domain cannot be used as a sending domain.'] },
      }),
    );
    renderPanel();

    await userEvent.type(screen.getByLabelText('Domain'), 'mail.lakio.et');
    await userEvent.click(screen.getByRole('button', { name: 'Add domain' }));

    expect(
      await screen.findByText('This domain cannot be used as a sending domain.'),
    ).toBeInTheDocument();
  });

  it('verifies and then waits before the next check', async () => {
    vi.mocked(domainsApi.verifyDomain).mockResolvedValue(verifiedDomain);
    renderPanel();

    await userEvent.click(await screen.findByRole('button', { name: 'Verify' }));

    expect(domainsApi.verifyDomain).toHaveBeenCalledWith('ws-1', 'dom-1');
    const waiting = await screen.findByRole('button', { name: /Verify \(\d+s\)/ });
    expect(waiting).toBeDisabled();
  });

  it('respects the wait the server asks for when verify is pressed too soon', async () => {
    vi.mocked(domainsApi.verifyDomain).mockRejectedValue(
      new LakioApiError({
        status: 429,
        code: 'RATE_LIMITED',
        message: 'This domain was checked a moment ago.',
        details: { retry_after: 7 },
      }),
    );
    renderPanel();

    await userEvent.click(await screen.findByRole('button', { name: 'Verify' }));

    expect(await screen.findByRole('button', { name: 'Verify (7s)' })).toBeDisabled();
  });

  it('lets an admin delete a domain after confirming', async () => {
    vi.mocked(domainsApi.deleteDomain).mockResolvedValue(undefined);
    renderPanel('ADMIN');

    await userEvent.click(await screen.findByRole('button', { name: 'Delete mail.addispay.et' }));
    expect(screen.getByText(/Email waiting to be sent from this domain will fail/)).toBeVisible();
    await userEvent.click(screen.getByRole('button', { name: 'Delete domain' }));

    expect(domainsApi.deleteDomain).toHaveBeenCalledWith('ws-1', 'dom-1');
  });

  it('lets a developer add and verify but not delete', async () => {
    renderPanel('DEVELOPER');

    expect(await screen.findByRole('button', { name: 'Verify' })).toBeEnabled();
    expect(screen.getByRole('button', { name: 'Add domain' })).toBeEnabled();
    expect(
      screen.queryByRole('button', { name: 'Delete mail.addispay.et' }),
    ).not.toBeInTheDocument();
  });

  it('shows a viewer the domains but no way to change them', async () => {
    renderPanel('VIEWER');

    expect(await screen.findByText('mail.addispay.et')).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Verify' })).not.toBeInTheDocument();
    expect(
      screen.queryByRole('button', { name: 'Delete mail.addispay.et' }),
    ).not.toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Add domain' })).toBeDisabled();
    expect(screen.getByText('Your role can see domains but not add or verify them.')).toBeVisible();
  });

  it.each([
    ['SUSPENDED', 'This workspace is suspended, so domains cannot be changed.'],
    ['ARCHIVED', 'This workspace is archived, so domains are read-only.'],
  ] as const)('blocks every change while the workspace is %s', async (status, reason) => {
    renderPanel('OWNER', status);

    expect(await screen.findByText('mail.addispay.et')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Add domain' })).toBeDisabled();
    expect(screen.queryByRole('button', { name: 'Verify' })).not.toBeInTheDocument();
    expect(
      screen.queryByRole('button', { name: 'Delete mail.addispay.et' }),
    ).not.toBeInTheDocument();
    expect(screen.getByText(reason)).toBeVisible();
  });
});
