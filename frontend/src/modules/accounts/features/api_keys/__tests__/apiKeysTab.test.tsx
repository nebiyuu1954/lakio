import { QueryClientProvider } from '@tanstack/react-query';
import { render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { beforeEach, describe, expect, it, vi } from 'vitest';

import { formatDateTime } from '@/core/lib/format';
import { createAppQueryClient } from '@/core/lib/queryClient';
import type { WorkspaceSummary } from '../../workspaces/api';
import * as apiKeysApi from '../api';
import { ApiKeysTab } from '../components/ApiKeysTab';

vi.mock('../api', async (importOriginal) => {
  const actual = await importOriginal<typeof import('../api')>();
  return {
    ...actual,
    fetchApiKeys: vi.fn(),
    createApiKey: vi.fn(),
    revokeApiKey: vi.fn(),
  };
});

function renderWithQuery(ui: React.ReactNode) {
  const queryClient = createAppQueryClient();
  return render(<QueryClientProvider client={queryClient}>{ui}</QueryClientProvider>);
}

const baseWorkspace: WorkspaceSummary = {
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

const sendingKey: apiKeysApi.ApiKey = {
  id: 'key-sending',
  name: 'Prod OTP Key',
  environment: 'LIVE',
  prefix: 'lk_live_abc123',
  scopes: ['sending_access'],
  created_by_email: 'owner@fintech.et',
  created_at: '2026-12-01T00:00:00Z',
  last_used_at: null,
  expires_at: null,
  revoked_at: null,
  revoked_by_email: null,
};

const fullAccessKey: apiKeysApi.ApiKey = {
  ...sendingKey,
  id: 'key-full',
  name: 'Admin Full Key',
  scopes: ['full_access'],
};

const revokedKey: apiKeysApi.ApiKey = {
  ...sendingKey,
  id: 'key-revoked',
  name: 'Old Key',
  revoked_at: '2026-12-02T00:00:00Z',
  revoked_by_email: 'owner@fintech.et',
};

const expiredKey: apiKeysApi.ApiKey = {
  ...sendingKey,
  id: 'key-expired',
  name: 'Expired Key',
  expires_at: '2020-01-01T00:00:00Z',
};

describe('API Keys Tab', () => {
  beforeEach(() => {
    vi.resetAllMocks();
    vi.mocked(apiKeysApi.fetchApiKeys).mockResolvedValue([sendingKey]);
    vi.mocked(apiKeysApi.revokeApiKey).mockResolvedValue(undefined);
    vi.mocked(apiKeysApi.createApiKey).mockResolvedValue({
      ...sendingKey,
      id: 'key-created',
      name: 'Local Dev Sandbox',
      environment: 'TEST',
      prefix: 'lk_test_a1b2c3d4',
      secret: 'lk_test_a1b2c3d4e5f60718293a4b5c6d7e8f90',
    });
  });

  it('hides the create and revoke actions from a VIEWER', async () => {
    renderWithQuery(<ApiKeysTab workspace={{ ...baseWorkspace, role: 'VIEWER' }} />);

    expect(await screen.findByText('Prod OTP Key')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Create key' })).toBeDisabled();
    expect(screen.getByRole('button', { name: 'Revoke' })).toBeDisabled();
  });

  it('lets a DEVELOPER create sending keys but disables every revoke', async () => {
    const user = userEvent.setup();
    vi.mocked(apiKeysApi.fetchApiKeys).mockResolvedValue([sendingKey, fullAccessKey]);
    renderWithQuery(<ApiKeysTab workspace={{ ...baseWorkspace, role: 'DEVELOPER' }} />);

    expect(await screen.findByText('Admin Full Key')).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'Create key' }));

    expect(await screen.findByLabelText('Sending only')).toBeEnabled();
    expect(screen.getByLabelText('Full access')).toBeDisabled();

    // The open modal dialog hides the table from the accessibility tree.
    await user.click(screen.getByRole('button', { name: 'Cancel' }));
    const revokeButtons = screen.getAllByRole('button', { name: 'Revoke' });
    expect(revokeButtons).toHaveLength(2);
    for (const button of revokeButtons) {
      expect(button).toBeDisabled();
    }
  });

  it('offers 30, 60, 90, custom, and no-expiry choices with no expiry selected', async () => {
    const user = userEvent.setup();
    renderWithQuery(<ApiKeysTab workspace={baseWorkspace} />);

    await user.click(await screen.findByRole('button', { name: 'Create key' }));
    const expiry = screen.getByLabelText('Expiry');
    const options = within(expiry)
      .getAllByRole('option')
      .map((option) => option.textContent);

    expect(options).toEqual(['No expiry (default)', '30 days', '60 days', '90 days', 'Custom…']);
    expect(expiry).toHaveValue('never');
  });

  it('sends preset and custom expiry day counts to the API', async () => {
    const user = userEvent.setup();
    renderWithQuery(<ApiKeysTab workspace={baseWorkspace} />);

    await user.click(await screen.findByRole('button', { name: 'Create key' }));
    await user.type(screen.getByLabelText('Name'), 'Thirty Day Key');
    await user.selectOptions(screen.getByLabelText('Expiry'), '30');
    await user.click(screen.getByRole('button', { name: 'Create key' }));

    expect(await screen.findByText('lk_test_a1b2c3d4e5f60718293a4b5c6d7e8f90')).toBeInTheDocument();
    expect(apiKeysApi.createApiKey).toHaveBeenCalledWith(
      'ws-1',
      expect.objectContaining({ name: 'Thirty Day Key', expires_in_days: 30 }),
    );
    await user.click(screen.getByRole('button', { name: 'Done' }));

    await user.click(screen.getByRole('button', { name: 'Create key' }));
    await user.type(screen.getByLabelText('Name'), 'Custom Day Key');
    await user.selectOptions(screen.getByLabelText('Expiry'), 'custom');
    await user.type(screen.getByLabelText('Custom days'), '45');
    await user.click(screen.getByRole('button', { name: 'Create key' }));

    expect(apiKeysApi.createApiKey).toHaveBeenLastCalledWith(
      'ws-1',
      expect.objectContaining({ name: 'Custom Day Key', expires_in_days: 45 }),
    );
  });

  it('lets an OWNER pick exactly one access level and sends only that one', async () => {
    const user = userEvent.setup();
    renderWithQuery(<ApiKeysTab workspace={baseWorkspace} />);

    await user.click(await screen.findByRole('button', { name: 'Create key' }));
    const sending = screen.getByRole('radio', { name: 'Sending only' });
    const full = screen.getByRole('radio', { name: 'Full access' });
    expect(sending).toBeChecked();
    expect(full).not.toBeChecked();

    await user.click(full);
    expect(full).toBeChecked();
    expect(sending).not.toBeChecked();

    await user.type(screen.getByLabelText('Name'), 'Admin Key');
    await user.click(screen.getByRole('button', { name: 'Create key' }));

    expect(apiKeysApi.createApiKey).toHaveBeenCalledWith(
      'ws-1',
      expect.objectContaining({ name: 'Admin Key', scopes: ['full_access'] }),
    );
  });

  it('names the access level of each key in plain words, older two-level keys included', async () => {
    const legacyKey: apiKeysApi.ApiKey = {
      ...sendingKey,
      id: 'key-legacy',
      name: 'Legacy Key',
      scopes: ['sending_access', 'full_access'],
    };
    vi.mocked(apiKeysApi.fetchApiKeys).mockResolvedValue([sendingKey, legacyKey]);
    renderWithQuery(<ApiKeysTab workspace={baseWorkspace} />);

    const sendingRow = (await screen.findByText('Prod OTP Key')).closest('tr');
    const legacyRow = screen.getByText('Legacy Key').closest('tr');
    expect(sendingRow).not.toBeNull();
    expect(legacyRow).not.toBeNull();
    expect(within(sendingRow as HTMLElement).getByText('Sending only')).toBeInTheDocument();
    expect(within(legacyRow as HTMLElement).getByText('Full access')).toBeInTheDocument();
  });

  it('shows an Expired badge and a never-expires value in the table', async () => {
    vi.mocked(apiKeysApi.fetchApiKeys).mockResolvedValue([expiredKey, sendingKey]);
    renderWithQuery(<ApiKeysTab workspace={baseWorkspace} />);

    expect(await screen.findByText('Expired Key')).toBeInTheDocument();
    expect(screen.getByText('Expired')).toBeInTheDocument();
    expect(screen.getAllByText('Never')).toHaveLength(1);
  });

  it('shows Last used as time ago within 24 hours and as a date after that', async () => {
    const hour = 60 * 60 * 1000;
    const threeDaysAgo = new Date(Date.now() - 72 * hour).toISOString();
    vi.mocked(apiKeysApi.fetchApiKeys).mockResolvedValue([
      { ...sendingKey, last_used_at: new Date(Date.now() - 2 * hour).toISOString() },
      { ...fullAccessKey, last_used_at: threeDaysAgo },
      { ...revokedKey, last_used_at: null },
    ]);
    renderWithQuery(<ApiKeysTab workspace={baseWorkspace} />);

    expect(await screen.findByText('2 hours ago')).toBeInTheDocument();
    expect(screen.getByText(formatDateTime(threeDaysAgo))).toBeInTheDocument();
    expect(screen.getByText('Not used yet')).toBeInTheDocument();
  });

  it('keeps revocation available while SUSPENDED but blocks new keys', async () => {
    const user = userEvent.setup();
    renderWithQuery(
      <ApiKeysTab
        workspace={{ ...baseWorkspace, status: 'SUSPENDED', suspended_reason: 'PAYMENT_FAILED' }}
      />,
    );

    expect(
      await screen.findByText(/new keys are blocked, but you can still revoke/i),
    ).toBeInTheDocument();
    expect(await screen.findByText('Prod OTP Key')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Create key' })).toBeDisabled();

    await user.click(screen.getByRole('button', { name: 'Revoke' }));
    await user.click(await screen.findByRole('button', { name: 'Revoke key' }));

    expect(apiKeysApi.revokeApiKey).toHaveBeenCalledWith('ws-1', 'key-sending');
  });

  it('disables every action once the workspace is ARCHIVED and marks revoked keys', async () => {
    vi.mocked(apiKeysApi.fetchApiKeys).mockResolvedValue([sendingKey, revokedKey]);
    renderWithQuery(<ApiKeysTab workspace={{ ...baseWorkspace, status: 'ARCHIVED' }} />);

    expect(await screen.findByText(/archived — keys are read-only/i)).toBeInTheDocument();
    expect(await screen.findByText('Old Key')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Create key' })).toBeDisabled();
    expect(screen.getByText('Revoked')).toBeInTheDocument();
    for (const button of screen.getAllByRole('button', { name: 'Revoke' })) {
      expect(button).toBeDisabled();
    }
  });

  it('reveals the raw secret exactly once after creating a key', async () => {
    const user = userEvent.setup();
    renderWithQuery(<ApiKeysTab workspace={baseWorkspace} />);

    await user.click(await screen.findByRole('button', { name: 'Create key' }));
    await user.type(screen.getByLabelText('Name'), 'Local Dev Sandbox');
    await user.click(screen.getByRole('button', { name: 'Create key' }));

    expect(await screen.findByText('lk_test_a1b2c3d4e5f60718293a4b5c6d7e8f90')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Copy secret' })).toBeInTheDocument();
    expect(screen.getByText(/only the HMAC hash is stored/i)).toBeInTheDocument();
    expect(apiKeysApi.createApiKey).toHaveBeenCalledWith(
      'ws-1',
      expect.objectContaining({ name: 'Local Dev Sandbox', expires_in_days: null }),
    );
  });
});
