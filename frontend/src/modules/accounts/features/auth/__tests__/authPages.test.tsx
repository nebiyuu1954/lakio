import { QueryClientProvider } from '@tanstack/react-query';
import { createMemoryHistory, createRouter, RouterProvider } from '@tanstack/react-router';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { StrictMode } from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';

import { routeTree } from '@/app/routeTree.gen';
import { LakioApiError } from '@/core/api/errors';
import { createAppQueryClient } from '@/core/lib/queryClient';
import * as authApi from '../api';

vi.mock('../api', async (importOriginal) => {
  const actual = await importOriginal<typeof import('../api')>();
  return {
    ...actual,
    fetchCurrentUser: vi.fn(),
    loginUser: vi.fn(),
    registerUser: vi.fn(),
    verifyEmail: vi.fn(),
    resendVerificationEmail: vi.fn(),
    deleteAccount: vi.fn(),
  };
});

async function renderAt(initialUrl: string, strict = false) {
  const queryClient = createAppQueryClient();
  const router = createRouter({
    routeTree,
    context: { queryClient },
    history: createMemoryHistory({ initialEntries: [initialUrl] }),
  });

  await router.load();

  const ui = (
    <QueryClientProvider client={queryClient}>
      <RouterProvider router={router} />
    </QueryClientProvider>
  );

  render(strict ? <StrictMode>{ui}</StrictMode> : ui);
  return { router };
}

describe('Auth pages (Slice 1)', () => {
  beforeEach(() => {
    vi.resetAllMocks();
    vi.mocked(authApi.fetchCurrentUser).mockResolvedValue(null);
  });

  it('handles EMAIL_NOT_VERIFIED on LoginPage with inline resend CTA', async () => {
    const user = userEvent.setup();
    vi.mocked(authApi.loginUser).mockRejectedValue(
      new LakioApiError({
        status: 403,
        code: 'EMAIL_NOT_VERIFIED',
        message: 'Please verify your email address before signing in.',
      }),
    );
    vi.mocked(authApi.resendVerificationEmail).mockResolvedValue({
      detail: 'If an account exists and is unverified, a verification link has been sent.',
    });

    await renderAt('/login');

    await user.type(await screen.findByLabelText('Email'), 'abebe@fintech.et');
    await user.type(screen.getByLabelText('Password'), 'StrongPassword123!');
    await user.click(screen.getByRole('button', { name: 'Sign in' }));

    expect(
      await screen.findByText('Please verify your email address before signing in.'),
    ).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Resend verification email' }));
    expect(authApi.resendVerificationEmail).toHaveBeenCalledWith({ email: 'abebe@fintech.et' });
  });

  it('validates password match and shows verification notice on RegisterPage', async () => {
    const user = userEvent.setup();
    vi.mocked(authApi.registerUser).mockResolvedValue({
      detail: 'Account created. Please check your email to verify your address.',
      user: {
        id: '11111111-1111-4111-8111-111111111111',
        email: 'selam@fintech.et',
        email_verified_at: null,
        terms_accepted_at: '2026-12-02T00:00:00Z',
        terms_version: '2026-11',
        created_at: '2026-12-02T00:00:00Z',
      },
    });

    await renderAt('/register');

    await user.type(await screen.findByLabelText('Work email'), 'selam@fintech.et');
    await user.type(screen.getByLabelText('Password'), 'StrongPassword123!');
    await user.type(screen.getByLabelText('Confirm password'), 'Mismatch123!');
    await user.click(screen.getByRole('button', { name: 'Create account' }));

    expect(await screen.findByText('Passwords do not match.')).toBeInTheDocument();
    expect(authApi.registerUser).not.toHaveBeenCalled();

    await user.clear(screen.getByLabelText('Confirm password'));
    await user.type(screen.getByLabelText('Confirm password'), 'StrongPassword123!');
    await user.click(screen.getByRole('button', { name: 'Create account' }));

    expect(await screen.findByText('Verify your email address')).toBeInTheDocument();
    expect(authApi.registerUser).toHaveBeenCalledWith({
      email: 'selam@fintech.et',
      password: 'StrongPassword123!',
    });
  });

  it('verifies single-use token exactly once even under React StrictMode', async () => {
    vi.mocked(authApi.verifyEmail).mockResolvedValue({
      detail: 'Email verified successfully.',
      email_verified_at: '2026-12-02T00:00:00Z',
    });

    await renderAt('/verify-email?token=signed-token-123', true);

    expect(await screen.findByText('Email verified successfully.')).toBeInTheDocument();
    await waitFor(() => {
      expect(authApi.verifyEmail).toHaveBeenCalledTimes(1);
    });
    expect(authApi.verifyEmail).toHaveBeenCalledWith({ token: 'signed-token-123' });
  });

  it('renders blocking workspace links when delete account returns 409', async () => {
    const user = userEvent.setup();
    vi.mocked(authApi.fetchCurrentUser).mockResolvedValue({
      id: '11111111-1111-4111-8111-111111111111',
      email: 'owner@fintech.et',
      email_verified_at: '2026-12-02T00:00:00Z',
      terms_accepted_at: '2026-12-02T00:00:00Z',
      terms_version: '2026-11',
      created_at: '2026-12-02T00:00:00Z',
    });
    vi.mocked(authApi.deleteAccount).mockRejectedValue(
      new LakioApiError({
        status: 409,
        code: 'OWNER_OF_ACTIVE_WORKSPACES',
        message:
          'Transfer ownership or archive your active workspaces before deleting your account.',
        details: {
          workspace_ids: ['b4c1d2e3-4411-489a-8c22-112233445566'],
        },
      }),
    );

    await renderAt('/account');

    await user.click(await screen.findByRole('button', { name: 'Delete account' }));
    await user.type(await screen.findByLabelText('Confirm current password'), 'StrongPassword123!');
    await user.click(screen.getByRole('button', { name: 'Delete my account' }));

    expect(
      await screen.findByText(/Transfer ownership or archive your active workspaces/i),
    ).toBeInTheDocument();
    expect(
      screen.getByRole('link', { name: /b4c1d2e3-4411-489a-8c22-112233445566/i }),
    ).toHaveAttribute(
      'href',
      '/workspaces/b4c1d2e3-4411-489a-8c22-112233445566/settings?tab=general',
    );
  });
});
