- **Status:** accepted
- **Last reviewed:** 2026-12-06
- **Owner:** Nebiyu

> **Implementation note ([`../../features/accounts/auth.md`](../../features/accounts/auth.md)):** Because DRF `APIView` bypasses Django's `CsrfViewMiddleware` and DRF `SessionAuthentication` enforces CSRF only when `request.user` is already authenticated, anonymous unsafe auth endpoints (`POST /auth/login`, `POST /auth/register`, `POST /auth/password-reset/confirm`, etc.) must be explicitly wrapped with `@method_decorator(csrf_protect, name="dispatch")` alongside `GET /auth/csrf` (`@ensure_csrf_cookie`).

# ADR-0002: Django Session Authentication for Dashboard Users

- **Status:** Accepted
- **Date:** 2026-11-27

## Context

In our Plunk research snapshot ([`workflows/authentication.md`](../../research/plunk/workflows/authentication.md)), Plunk authenticates dashboard users using a stateless 168-hour JWT stored in an `HttpOnly` cookie (`next_token`) paired with a manual `assertTrustedOrigin()` header check and a 1-hour Redis user cache. Because JWTs are stateless, logout and password reset do not immediately revoke issued tokens, and split-domain cookie setups force `SameSite=None`.

For a modular monolith with PostgreSQL + Redis, managing custom stateless JWT revocation adds unnecessary complexity and subtle stale-cache windows on security-critical paths.

## Decision

Use **Django's built-in server-side session authentication** (`SessionMiddleware`, backed by Redis/DB) for all human dashboard requests:

- Store only an opaque session ID in an `HttpOnly` cookie (`SESSION_COOKIE_HTTPONLY = True`).
- Keep `CSRF_COOKIE_HTTPONLY = False` so the frontend reads the CSRF cookie, and enforce Django's `CsrfViewMiddleware` on all unsafe HTTP methods (`POST`, `PUT`, `PATCH`, `DELETE`).
- Support immediate server-side revocation on logout (`logout()`), account suspension, and password change/reset (`update_session_auth_hash()` / session purge).
- Do not share dashboard sessions with `/v1/*` programmatic API endpoints (`ApiKey` plane stays strictly separate).

## Decision Confirmed

Decision confirmed 2026-11-27: dashboard SPA and Django API deploy under the same registrable domain (e.g. `app.example.com` + `/api`). `SESSION_COOKIE_SAMESITE='Lax'`. CSRF enforced by `CsrfViewMiddleware`. No `assertTrustedOrigin`-style workaround needed.

## Consequences

- **Positive:** Native instant session revocation on logout/password reset; mature built-in CSRF protection; zero JWT signing-key rotation or stale password-hash cache bugs.
- **Negative:** Requires session-store lookup per dashboard request (negligible via Redis) and careful cookie/proxy configuration for local development and production TLS.
- **Neutral:** Non-browser clients cannot share dashboard sessions and instead use the separate API-key authentication plane ([ADR-0003](0003-api-key-hashing.md)).

## Alternatives Considered

- **Stateless `HttpOnly` JWT cookies (Plunk model):** Rejected due to non-revocable 7-day tokens after logout/compromise and origin-check fragility.
- **External OIDC / JWKS identity service:** Rejected as unnecessary overhead for a modular monolith ([ADR-0001](0001-modular-monolith.md)).

## Links to Affected Docs

- [`../../features/accounts/auth.md`](../../features/accounts/auth.md)
- [`../../research/plunk/workflows/authentication.md`](../../research/plunk/workflows/authentication.md)
