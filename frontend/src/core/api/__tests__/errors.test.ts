import { describe, expect, it, vi } from 'vitest';

import { applyServerValidationErrors, LakioApiError, toLakioApiError } from '../errors';

describe('LakioApiError helpers', () => {
  it('normalizes canonical Django error envelopes', () => {
    const err = toLakioApiError(403, {
      code: 'WORKSPACE_DISABLED',
      message: 'Workspace is suspended or archived.',
      details: { status: 'SUSPENDED' },
      request_id: '00000000-0000-4000-8000-000000000001',
    });

    expect(err).toBeInstanceOf(LakioApiError);
    expect(err.status).toBe(403);
    expect(err.code).toBe('WORKSPACE_DISABLED');
    expect(err.requestId).toBe('00000000-0000-4000-8000-000000000001');
  });

  it('maps VALIDATION_ERROR field details onto React Hook Form setError', () => {
    const setError = vi.fn();
    const err = new LakioApiError({
      status: 400,
      code: 'VALIDATION_ERROR',
      message: 'Request validation failed.',
      details: { email: ['A user with this email already exists.'] },
    });

    const formBanner = applyServerValidationErrors<{ email: string }>(err, setError);
    expect(formBanner).toBeNull();
    expect(setError).toHaveBeenCalledWith('email', {
      type: 'server',
      message: 'A user with this email already exists.',
    });
  });
});
