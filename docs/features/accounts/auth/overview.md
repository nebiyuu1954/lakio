- **Status:** accepted
- **Last reviewed:** 2026-11-30
- **Owner:** unassigned

# Dashboard Authentication Plane (`accounts/features/auth/`)

Implements Lakio's human-facing dashboard authentication plane using Django's built-in server-side sessions (`cached_db`), explicit CSRF protection, verify-first email verification, and dual-dimension DRF rate limiting ([ADR-0002](../../../architecture/decisions/0002-dashboard-auth-sessions.md), [authentication.md](../../../architecture/backend/authentication.md)).

## What This Feature Does

1. **CSRF Bootstrap & JSON Failure Handling:**
   - `GET /api/auth/csrf` ([views.py](../../../../backend/apps/accounts/features/auth/views.py)) issues the `csrftoken` cookie (`CSRF_COOKIE_HTTPONLY = False`, `SameSite=Lax`) and returns it in JSON.
   - All anonymous `POST` endpoints wrap `dispatch` with `@csrf_protect`, while authenticated endpoints enforce CSRF via DRF `SessionAuthentication`.
   - `CSRF_FAILURE_VIEW = "core.exceptions.csrf_failure_view"` guarantees failed CSRF checks return `{code: "CSRF_FAILED", ...}` (`403`) rather than HTML.
2. **Verify-First Registration & Single-Use Email Verification:**
   - `POST /api/auth/register` normalizes emails to trimmed lowercase, validates passwords against `AUTH_PASSWORD_VALIDATORS`, stamps `terms_accepted_at` and server-controlled `terms_version` (`settings.CURRENT_TERMS_VERSION`), creates the `User` without issuing a session yet, and emails a `TimestampSigner` verification token (`1h` TTL, bound to `uid` and `email`).
   - `POST /api/auth/verify-email` verifies the token once inside `transaction.atomic()` (`select_for_update()`) and sets `email_verified_at`.
   - `POST /api/auth/verify-email/resend` accepts `{email}` anonymously and always returns `200 OK` without leaking whether the email exists or is already verified.
3. **Session Login, Profile, Account Deletion & Instant Logout:**
   - `POST /api/auth/login` verifies credentials via `authenticate()` first (returning generic `401 INVALID_CREDENTIALS` on wrong password or inactive user), then enforces `email_verified_at is not None` (`403 EMAIL_NOT_VERIFIED` only after credentials match), and creates a server-side session (`SESSION_ENGINE = "django.contrib.sessions.backends.cached_db"`).
   - `GET /api/auth/me` returns the signed-in user's profile; `DELETE /api/auth/me` requires `current_password` + CSRF, blocks (`409 OWNER_OF_ACTIVE_WORKSPACES`) while the caller owns any non-`ARCHIVED` workspace, and otherwise deletes the account + logs out while keeping `AuditEvent` (`actor = SET_NULL`).
   - `POST /api/auth/logout` flushes the server-side session immediately (`204 No Content`).
4. **Password Change & Password Reset (Session Invalidation):**
   - `POST /api/auth/password/change` validates `current_password` + `new_password`, updates `user.password`, and calls `update_session_auth_hash()` so the active browser remains signed in while all other sessions automatically fail `_auth_user_hash` checks on their next request.
   - `POST /api/auth/password-reset` sends a `PasswordResetTokenGenerator` link silently (`200 OK` always). `POST /api/auth/password-reset/confirm` updates the password without calling `update_session_auth_hash()`, invalidating every active session across all browsers.
5. **Dual-Dimension Throttling ([throttles.py](../../../../backend/apps/accounts/features/auth/throttles.py)):**
   - `login`: `5/min` per IP + `5/min` per SHA-256 normalized email.
   - `register`: `5/hour` per IP.
   - `password-reset`: `3/hour` per IP + `3/hour` per normalized email.
   - `password-reset/confirm`: `5/hour` per IP.
   - `verify-email/resend`: `3/hour` per IP + `3/hour` per normalized email.

## Decisions & Rejected Alternatives

| Decision | Why We Chose It | Rejected Alternative |
| :--- | :--- | :--- |
| **Custom DRF views + Django sessions (`ADR-0002`)** | Instant logout/reset revocation, native `_auth_user_hash` invalidation, and exact CSRF/throttle control. | **Plunk's 168h JWT cookie + 1h Redis cache** (non-revocable, stale password cache bugs) or **`djoser`** (JWT/token-oriented, heavy overrides). |
| **`cached_db` session engine** | Sub-millisecond Redis reads backed by PostgreSQL `django_session` durability if Redis restarts. | **`db`-only** (extra Postgres query per dashboard request) or **`cache`-only** (Redis flush logs out all users). |
| **Verify-first login (`EMAIL_VERIFICATION_REQUIRED = True`)** | Confirms inbox ownership before issuing sessions; checking password *before* `email_verified_at` prevents pre-auth enumeration. | **Auto-login on register** (allows unverified accounts to hold active sessions). |
| **Duplicate register -> `400 VALIDATION_ERROR`** | Clear developer UX while PostgreSQL `uniq_user_email_ci` guarantees single account per email. | **Silent `202 Accepted` on register** (confuses real developers who forgot they signed up). |
| **Server-stamped `CURRENT_TERMS_VERSION`** | Prevents client spoofing of `terms_version` (matching Plunk's `UserService.termsAcceptance()`). | **Client-supplied `terms_version` string.** |

## Cross-Links

- [ADR-0002: Dashboard Session Auth](../../../architecture/decisions/0002-dashboard-auth-sessions.md)
- [Backend Authentication Spec](../../../architecture/backend/authentication.md)
- [Auth JSON Request / Response Scenarios](request-response.md)
