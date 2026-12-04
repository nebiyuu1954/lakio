- **Status:** accepted
- **Last reviewed:** 2026-12-04
- **Owner:** Nebiyu
- **Implementation:** partial

> This document specifies the target authentication design established in [ADR-0002](../decisions/0002-dashboard-auth-sessions.md), [ADR-0007](../decisions/0007-api-key-lookup-and-sandbox-keys.md) (superseding [ADR-0003](../decisions/0003-api-key-hashing.md)), [ADR-0005](../decisions/0005-tenancy-model.md), [ADR-0008](../decisions/0008-workspace-ownership-and-lifecycle.md), and [ADR-0010](../decisions/0010-lakio-naming-and-key-prefixes.md).

# Backend Authentication Design (`accounts`)

This specification translates our authentication model from [ADR-0002](../decisions/0002-dashboard-auth-sessions.md), [ADR-0007](../decisions/0007-api-key-lookup-and-sandbox-keys.md), and [ADR-0010](../decisions/0010-lakio-naming-and-key-prefixes.md). For how Plunk currently implements auth (stateless 168h JWT cookies and plaintext `pk_`/`sk_` keys), see **what Plunk does** in [`../../research/plunk/workflows/authentication.md`](../../research/plunk/workflows/authentication.md).

## Two Strict Authentication Planes

1. **Dashboard Plane (Human Users):** Authenticates via Django server-side sessions (`HttpOnly` session cookie + explicit CSRF enforcement) using a custom `accounts.User` model (`UUIDField` primary key, case-insensitive normalized unique `email`, `email_verified_at`, `is_active`).
2. **Public Developer API Plane (`/v1/*`):** Authenticates via `Authorization: Bearer lk_live_<secret>` (production) or `lk_test_<secret>` (Sandbox Inbox mode) resolved through `ApiKeyAuthentication` (DRF `BaseAuthentication`). Public API endpoints disable `SessionAuthentication` and CSRF checks so developer server traffic never overlaps cookie CSRF surfaces.

## Dashboard Flows

- **Registration & Email Verification:** Normalize email addresses to lowercase on write (`UserManager` / `clean()`) and on login lookup; hash passwords with Django's default Argon2/PBKDF2 hashers (`AUTH_PASSWORD_VALIDATORS`); send time-limited signed verification tokens (`django.core.signing.TimestampSigner` or hashed single-use token) when email verification is enabled.
- **Login & Logout:** Authenticate via Django `authenticate()` / `login()` (after lowercasing the email input) to issue an `HttpOnly` session ID stored in Redis/PostgreSQL; `logout()` destroys the server-side session immediately (eliminating Plunk's non-revocable 7-day JWT risk).
- **Password Reset & Change:** Use Django's built-in single-use password reset token generator (`PasswordResetTokenGenerator`), which invalidates automatically once the password hash changes. On **authenticated password change**, call `update_session_auth_hash()` so the current session stays signed in while purging other active sessions; on **unauthenticated password reset**, purge all active sessions for the user without calling `update_session_auth_hash()` (there is no logged-in session to preserve).
- **Auth Endpoint Throttling:** Apply DRF scoped rate limiting (`ScopedRateThrottle` backed by Redis) on anonymous and sensitive auth endpoints: login (`5/min` per IP + per normalized email), registration (`5/hour` per IP), password-reset request (`3/hour` per IP/email), password-reset confirm (`5/hour` per IP), and verification-email resend (`3/hour` per user/IP), returning `429` with the standard error envelope.
- **Same-Site Deployment & DRF CSRF Enforcement:** Per [ADR-0002](../decisions/0002-dashboard-auth-sessions.md), dashboard and API share one top-level site (`SESSION_COOKIE_HTTPONLY = True`, `SESSION_COOKIE_SAMESITE = 'Lax'`, `CSRF_COOKIE_HTTPONLY = False`). Because DRF `APIView` bypasses standard Django `CsrfViewMiddleware` and DRF `SessionAuthentication` enforces CSRF **only** when a user is already authenticated, anonymous unsafe auth endpoints (`POST /auth/login`, `POST /auth/register`, `POST /auth/password-reset/confirm`, etc.) **must** be wrapped with `@method_decorator(csrf_protect, name="dispatch")`, paired with a `GET /auth/csrf` (`@ensure_csrf_cookie`) bootstrap endpoint so browser clients always hold a valid CSRF token before submitting credentials (preventing Login-CSRF).

## Developer API Key Verification Flow

1. `ApiKeyAuthentication` extracts the raw token after `Bearer ` and requires either the `lk_live_` (`LIVE`) or `lk_test_` (`TEST` Sandbox Inbox) prefix (per [ADR-0007](../decisions/0007-api-key-lookup-and-sandbox-keys.md) and [ADR-0010](../decisions/0010-lakio-naming-and-key-prefixes.md)).
2. Computes `key_hash = HMAC-SHA256(pepper, raw_key)` across configured active `SERVER_PEPPERS` (current `pepper_version` first, falling back to prior active rotation versions), queries `accounts.ApiKey` by `key_hash` with `select_related("workspace")`, then calls `ApiKey.is_active(at=now)` to reject revoked or expired keys. The current implementation does not add `revoked_at` / `expires_at` predicates to the SQL query.
3. Rejects missing/invalid/revoked/expired tokens with `401` (`code` mapped in the global DRF exception handler).
4. Attaches the resolved `ApiKey` (with `workspace`, `environment`, and `scopes`) onto `request.auth` without ever caching raw secrets or returning key secrets in list serializers. Live SES send paths additionally enforce `workspace.status == ACTIVE`, whereas `lk_test_` keys route to the Sandbox Inbox without external dispatch. `lk_live_` keys may be created before the workspace is `ACTIVE`; only external dispatch waits for `ACTIVE` ([ADR-0013](../decisions/0013-api-key-lifecycle-scope-and-expiry.md) decision 4).
5. Updates `last_used_at` on a throttled cadence to avoid write amplification on hot send paths.
