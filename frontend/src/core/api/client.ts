import createClient, { type Middleware } from 'openapi-fetch';

import { env } from '../lib/env';
import { toLakioApiError } from './errors';
import type { paths } from './schema';

const UNSAFE_METHODS = new Set(['POST', 'PUT', 'PATCH', 'DELETE']);

let csrfBootstrapPromise: Promise<string | null> | null = null;

function readCsrfCookie(): string | null {
  if (typeof document === 'undefined') return null;
  const match = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/);
  return match?.[1] ? decodeURIComponent(match[1]) : null;
}

async function ensureCsrfToken(forceRefresh = false): Promise<string | null> {
  if (!forceRefresh) {
    const existing = readCsrfCookie();
    if (existing) return existing;
  }

  if (!csrfBootstrapPromise) {
    csrfBootstrapPromise = fetch(`${env.apiOrigin}/api/auth/csrf`, {
      method: 'GET',
      credentials: 'include',
    })
      .then(async (res) => {
        if (!res.ok) return readCsrfCookie();
        const data = (await res.json().catch(() => null)) as { csrf_token?: string } | null;
        return readCsrfCookie() ?? data?.csrf_token ?? null;
      })
      .catch(() => readCsrfCookie())
      .finally(() => {
        csrfBootstrapPromise = null;
      });
  }

  return csrfBootstrapPromise;
}

const csrfAndErrorMiddleware: Middleware = {
  async onRequest({ request }) {
    if (UNSAFE_METHODS.has(request.method.toUpperCase())) {
      const token = await ensureCsrfToken(false);
      if (token && !request.headers.has('X-CSRFToken')) {
        request.headers.set('X-CSRFToken', token);
      }
    }
    return request;
  },
  async onResponse({ request, response }) {
    if (response.ok) return response;

    // Parse clone so callers still inspect errors consistently without draining original stream.
    const body = await response
      .clone()
      .json()
      .catch(() => null);

    const parsedError = toLakioApiError(response.status, body);

    // Retry once if CSRF token rotated (e.g. after login/logout in another tab).
    if (
      response.status === 403 &&
      parsedError.code === 'CSRF_FAILED' &&
      UNSAFE_METHODS.has(request.method.toUpperCase()) &&
      !request.headers.has('X-Lakio-Csrf-Retried')
    ) {
      const freshToken = await ensureCsrfToken(true);
      if (freshToken) {
        const retriedHeaders = new Headers(request.headers);
        retriedHeaders.set('X-CSRFToken', freshToken);
        retriedHeaders.set('X-Lakio-Csrf-Retried', '1');
        const retriedRequest = new Request(request, { headers: retriedHeaders });
        const retryResponse = await fetch(retriedRequest);
        if (retryResponse.ok) return retryResponse;

        const retryBody = await retryResponse
          .clone()
          .json()
          .catch(() => null);
        throw toLakioApiError(retryResponse.status, retryBody);
      }
    }

    throw parsedError;
  },
};

export const apiClient = createClient<paths>({
  baseUrl: env.apiOrigin,
  credentials: 'include',
  // Defer globalThis.fetch lookup so Vitest spies and runtime polyfills intercept requests cleanly.
  fetch: (request: Request) => globalThis.fetch(request),
});

apiClient.use(csrfAndErrorMiddleware);
