import { QueryClientProvider } from '@tanstack/react-query';
import { createMemoryHistory, createRouter, RouterProvider } from '@tanstack/react-router';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { beforeEach, describe, expect, it, vi } from 'vitest';

import { routeTree } from '@/app/routeTree.gen';
import { LakioApiError } from '@/core/api/errors';
import { createAppQueryClient } from '@/core/lib/queryClient';
import * as authApi from '../../auth/api';
import * as invitationsApi from '../api';

vi.mock('../../auth/api', async (importOriginal) => {
  const actual = await importOriginal<typeof import('../../auth/api')>();
  return {
    ...actual,
    fetchCurrentUser: vi.fn(),
  };
});

vi.mock('../api', async (importOriginal) => {
  const actual = await importOriginal<typeof import('../api')>();
  return {
    ...actual,
    acceptInvitation: vi.fn(),
  };
});

async function renderAt(url: string) {
  const queryClient = createAppQueryClient();
  const router = createRouter({
    routeTree,
    context: { queryClient },
    history: createMemoryHistory({ initialEntries: [url] }),
  });

  await router.load();

  render(
    <QueryClientProvider client={queryClient}>
      <RouterProvider router={router} />
    </QueryClientProvider>,
  );
}

describe('AcceptInvitePage', () => {
  beforeEach(() => {
    vi.resetAllMocks();
  });

  it('preserves invitation redirect when visitor is logged out', async () => {
    vi.mocked(authApi.fetchCurrentUser).mockResolvedValue(null);
    await renderAt('/accept-invite?token=inv-tok-99');

    const signInLink = await screen.findByRole('link', { name: 'Sign in to accept' });
    expect(signInLink).toHaveAttribute(
      'href',
      '/login?redirect=%2Faccept-invite%3Ftoken%3Dinv-tok-99',
    );
  });

  it('displays INVITATION_EMAIL_MISMATCH error when signed-in email differs', async () => {
    const user = userEvent.setup();
    vi.mocked(authApi.fetchCurrentUser).mockResolvedValue({
      id: 'u-1',
      email: 'other@fintech.et',
      email_verified_at: '2026-12-01T00:00:00Z',
      terms_accepted_at: '2026-12-01T00:00:00Z',
      terms_version: '2026-11',
      created_at: '2026-12-01T00:00:00Z',
    });
    vi.mocked(invitationsApi.acceptInvitation).mockRejectedValue(
      new LakioApiError({
        status: 403,
        code: 'INVITATION_EMAIL_MISMATCH',
        message: 'This invitation was issued to a different email address.',
        requestId: 'req-123',
      }),
    );

    await renderAt('/accept-invite?token=inv-tok-99');

    await user.click(await screen.findByRole('button', { name: 'Accept invitation' }));
    expect(
      await screen.findByText('This invitation was issued to a different email address.'),
    ).toBeInTheDocument();
  });
});
