- **Status:** accepted
- **Last reviewed:** 2026-12-04
- **Owner:** Nebiyu
- **Implementation:** partial

# Frontend API Client, OpenAPI Codegen & Authentication Flow

This specification documents how the React + Vite SPA communicates with Lakio's DRF backend ([ADR-0002](../decisions/0002-dashboard-auth-sessions.md), [ADR-0004](../decisions/0004-api-framework.md), [ADR-0012](../decisions/0012-frontend-stack-and-structure.md))—mirroring [`../backend/authentication.md`](../backend/authentication.md) and [`../backend/api/README.md`](../backend/api/README.md).

## 1. Same-Origin `/api` Prefix & Vite Dev Proxy

Per [ADR-0002](../decisions/0002-dashboard-auth-sessions.md#L29) and [ADR-0012](../decisions/0012-frontend-stack-and-structure.md), the browser only ever talks to **one origin** (`http://localhost:3000` locally, matching `FRONTEND_URL` in [`backend/config/settings/base.py`](../../../backend/config/settings/base.py#L118); `https://app.lakio.et` in production):

- **Django API routes** live under `/api/*` (for example, `/api/auth/login`, `/api/workspaces/<uuid>/members`, `/api/schema/`).
- **React SPA routes** own everything outside `/api/*` and `/admin/*` (`/`, `/login`, `/verify-email`, `/reset-password`, `/accept-invite`, `/workspaces/$workspaceId/...`).
- **Local Vite dev (`vite.config.ts`):** Vite runs on `port: 3000` (`strictPort: true`) and proxies `/api` requests to `http://127.0.0.1:8000` (`changeOrigin: false` so `Host` and cookie origin stay consistent on `localhost:3000`).
- **Production reverse proxy (Nginx/Caddy):** Forwards `/api/*` and `/admin/*` to Django/Gunicorn, and serves static `frontend/dist/index.html` fallback for all SPA routes.

> **Direct S3/MinIO Presigned Uploads (`src/core/api/upload.ts`):** Binary uploads (Phase 2 `mail` attachments and Phase 3 `billing` CBE/Telebirr receipt screenshots) use a standalone `uploadToPresignedUrl()` helper that PUTs/POSTs straight to S3/MinIO without `openapi-fetch` cookies or `X-CSRFToken` headers.
>
> **Bootstrap Config (`GET /api/config`):** `src/core/lib/env.ts` reads typed `VITE_*` build-time variables, while `useAppConfig()` will consume `GET /api/config` once that core endpoint ships in Feat 2 (`api/README.md`).

## 2. OpenAPI TypeScript Codegen (`drf-spectacular` -> `openapi-typescript`)

Because the backend is Python/Django rather than TypeScript, Lakio replaces Plunk's `@plunk/shared` package with code-first OpenAPI generation:

1. Django exports the OpenAPI 3.0 schema via `GET /api/schema/` (or `python manage.py spectacular --file schema.yaml --fail-on-warn`).
2. `npm run openapi:gen` runs `openapi-typescript` against the schema to produce `frontend/src/core/api/schema.d.ts`.
3. `src/core/api/client.ts` instantiates `createClient<paths>({ baseUrl: "", credentials: "include" })` using `openapi-fetch` (because Django's OpenAPI schema paths already start with `/api/...`).
4. Every feature's `api.ts` gets end-to-end compile-time typing for path params, query params, request JSON bodies, and `2xx`/`4xx`/`5xx` payloads directly from DRF serializers.

## 3. Session Cookie & Double-Submit CSRF Lifecycle

Django uses `HttpOnly`, `SameSite=Lax` `sessionid` cookies paired with `CSRF_COOKIE_HTTPONLY = False` (`csrftoken` cookie) and `@csrf_protect` on anonymous `POST /api/auth/*` endpoints ([`../backend/authentication.md`](../backend/authentication.md#L22)).

### `src/core/api/client.ts` Middleware Rules

1. **Always send cookies:** Every request passes `credentials: "include"` so the browser attaches `sessionid` and `csrftoken` automatically on the same origin.
2. **CSRF cookie bootstrap:** Before any unsafe method (`POST`, `PUT`, `PATCH`, `DELETE`), middleware reads `document.cookie` for `csrftoken=...`. If missing (fresh browser session before visiting login/register), it calls `GET /api/auth/csrf` once (deduplicated via an in-flight singleton promise) to set the cookie and obtain `csrf_token`.
3. **Header injection:** Attaches `X-CSRFToken: <token>` on every `POST`, `PUT`, `PATCH`, and `DELETE` request.
4. **403 CSRF recovery (retry once):** If an unsafe call returns `403` with `code === "CSRF_FAILED"` (for instance, stale tab after login/logout rotated the CSRF token), the middleware refreshes `GET /api/auth/csrf` and retries the request **once** automatically. *(Never retry `401`, `400`, or non-CSRF `403` responses.)*
5. **Correlation header:** Optionally reads `X-Request-ID` from error responses (already echoed in JSON `request_id`).

## 4. Canonical Error Normalization (`{code, message, details, request_id}`)

Every Django `4xx`/`5xx` error returns `ErrorEnvelopeSerializer` ([`backend/core/exceptions.py`](../../../backend/core/exceptions.py#L19-L25)):

```json
{
  "code": "VALIDATION_ERROR",
  "message": "Request validation failed.",
  "details": { "email": ["A user with this email already exists."] },
  "request_id": "b1c2d3e4-1111-4111-8111-222233334444"
}
```

`src/core/api/errors.ts` wraps every non-`2xx` response into a typed `LakioApiError` class (`status`, `code`, `message`, `details`, `requestId`):

| HTTP / `code` | Frontend Handling |
| :--- | :--- |
| `400 VALIDATION_ERROR` | Map `details[fieldName]` arrays onto React Hook Form fields via `applyServerValidationErrors(err, form.setError)` (falling back to form-level alert for `non_field_errors` / `detail`). |
| `401 INVALID_CREDENTIALS` / `403 NOT_AUTHENTICATED` | On `/api/auth/me`, treat unauthenticated response as `null` user (redirecting protected routes to `/login?redirect=...`); on login form, display `"Invalid email or password."`. |
| `403 EMAIL_NOT_VERIFIED` | Show inline verification notice with a one-click **"Resend verification email"** button (`POST /api/auth/verify-email/resend`). |
| `403 WORKSPACE_DISABLED` / `403 SUSPENDED_WORKSPACE_EXISTS` | Refresh workspace query cache so the `SUSPENDED`/`ARCHIVED` banner reflects reality and explain the restriction cleanly. |
| `404 NOT_FOUND` | Show scoped not-found state (consistent with cross-tenant isolation returning `404`, never `403`). |
| `409 OWNER_OF_ACTIVE_WORKSPACES` | On account deletion (`DELETE /api/auth/me`), display the blocking `details.workspace_ids` with links to transfer ownership or archive each workspace. |
| `429 RATE_LIMIT_EXCEEDED` | Disable submit button briefly and show countdown using `details.retry_after_seconds`. |
| `500 INTERNAL_ERROR` / Network failure | Toast/banner displaying friendly message + copyable `request_id` for support debugging. |

## 5. TanStack Query Conventions (Replacing Plunk's SWR)

- **Workspace-scoped QueryKeys:** Every tenant query includes `workspaceId` explicitly in its array key so switching tabs or workspaces never leaks or clobbers cache entries:
  - User & global: `["auth", "me"]`, `["workspaces"]`
  - Tenant-scoped: `["workspace", workspaceId, "detail"]`, `["workspace", workspaceId, "members"]`, `["workspace", workspaceId, "invitations"]`, `["workspace", workspaceId, "audit-events", { page, pageSize, action }]`
- **No premature mount requests:** Tenant hooks enforce `enabled: Boolean(workspaceId)`.
- **Sensible retry policy:** Disable automatic retries on `4xx` client errors (`retry: (count, err) => !(err instanceof LakioApiError && err.status < 500) && count < 1`).
- **Session teardown on logout / account deletion:** `useLogout` and `useDeleteAccount` call `queryClient.clear()` immediately after `POST /api/auth/logout` or `DELETE /api/auth/me` so private tenant data never lingers in memory.
- **No global cache wipe on workspace switch:** Unlike Plunk's `mutate(() => true)`, switching workspaces simply navigates to `/workspaces/$workspaceId/...`—cached data per `workspaceId` stays cleanly isolated.
