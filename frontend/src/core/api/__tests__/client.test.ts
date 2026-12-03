import { afterEach, describe, expect, it, vi } from 'vitest';

import { apiClient } from '../client';

describe('apiClient routing & CSRF middleware', () => {
  afterEach(() => {
    vi.restoreAllMocks();
    document.cookie = 'csrftoken=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/';
  });

  it('calls /api/... without doubling the /api prefix', async () => {
    const fetchSpy = vi.spyOn(globalThis, 'fetch').mockResolvedValue(
      new Response(JSON.stringify({ id: 'u1', email: 'a@b.et' }), {
        status: 200,
        headers: { 'Content-Type': 'application/json' },
      }),
    );

    await apiClient.GET('/api/auth/me');

    const req = fetchSpy.mock.calls[0]?.[0] as Request;
    expect(new URL(req.url, 'http://localhost:3000').pathname).toBe('/api/auth/me');
  });

  it('bootstraps /api/auth/csrf before unsafe POST and sends X-CSRFToken', async () => {
    const fetchSpy = vi
      .spyOn(globalThis, 'fetch')
      .mockResolvedValueOnce(
        new Response(JSON.stringify({ csrf_token: 'tok-123' }), {
          status: 200,
          headers: { 'Content-Type': 'application/json' },
        }),
      )
      .mockResolvedValueOnce(
        new Response(JSON.stringify({ id: 'u1', email: 'a@b.et' }), {
          status: 200,
          headers: { 'Content-Type': 'application/json' },
        }),
      );

    await apiClient.POST('/api/auth/login', {
      body: { email: 'a@b.et', password: 'StrongPassword123!' },
    });

    expect(new URL(String(fetchSpy.mock.calls[0]?.[0])).pathname).toBe('/api/auth/csrf');
    const loginReq = fetchSpy.mock.calls[1]?.[0] as Request;
    expect(new URL(loginReq.url).pathname).toBe('/api/auth/login');
    expect(loginReq.headers.get('X-CSRFToken')).toBe('tok-123');
  });
});
