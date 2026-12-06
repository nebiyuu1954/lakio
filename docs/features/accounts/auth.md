- **Status:** accepted
- **Last reviewed:** 2026-12-06
- **Owner:** Nebiyu
- **Implementation:** implemented
- **Milestone:** M0

# Feature: Dashboard Auth (`accounts`)

## What it does

Lets a person create a Lakio account with their email, prove they own that inbox, log in to the dashboard, and change, reset, or delete their account. Logins are server-side sessions that can be ended instantly. API keys are a separate login path for programs ([`api-keys.md`](api-keys.md)).

## Who can use it

| Caller | How they authenticate | Endpoints |
| :--- | :--- | :--- |
| Anyone | None, but must send the CSRF token | `csrf`, `register`, `verify-email`, `verify-email/resend`, `login`, `password-reset`, `password-reset/confirm` |
| Logged-in user | Session cookie + CSRF token | `me` (read, delete), `logout`, `password/change` |

## Needs (dependencies)

| From | What it needs | Why |
| :--- | :--- | :--- |
| Email sending | Deliver verification and reset links | Proves inbox ownership |
| Redis + PostgreSQL | Store sessions and rate-limit counters | Fast reads, survives a Redis restart |
| `workspaces` | Whether the user owns a non-archived workspace | Blocks account deletion until ownership moves |

## Inputs

All under `/api/auth/`.

| Endpoint | Purpose |
| :--- | :--- |
| `GET csrf` | Gives the browser its CSRF token before any login form is sent |
| `POST register` | Creates the account (email, password); sends a verification link; does **not** log in |
| `POST verify-email` | Uses the link's token once to mark the email verified |
| `POST verify-email/resend` | Sends a new link; always answers the same way |
| `POST login` | Starts a session |
| `POST logout` | Ends the session immediately |
| `GET me` / `DELETE me` | Shows the profile / deletes the account (needs the current password) |
| `POST password/change` | Changes password while logged in |
| `POST password-reset` / `POST password-reset/confirm` | Emails a reset link / sets a new password with it |

Example: `POST /api/auth/register`

    { "email": "  Abebe.K@Fintech.ET ", "password": "StrongPassword123!" }

## Outputs

| Kind | What |
| :--- | :--- |
| HTTP response | `201` with the new user and "check your email"; no session cookie yet |
| Cookies | `sessionid` (scripts cannot read it, 7-day life), `csrftoken` (readable so the dashboard can send it back) |
| Emails | Verification link (valid 1 hour); password reset link (valid 1 hour) |
| Data written | `User` row; session rows |
| Audit | Deleting an account keeps that user's audit history, with the actor emptied |

Example response:

    {
      "detail": "Account created. Please check your email to verify your address.",
      "user": { "id": "6f7e…", "email": "abebe.k@fintech.et", "email_verified_at": null,
                "terms_accepted_at": "2026-11-30T19:40:00Z", "terms_version": "2026-11" }
    }

## Data it owns

**`User`**

| Field | Meaning |
| :--- | :--- |
| `id` | UUID |
| `email` | Login name, stored trimmed and lowercase; unique regardless of letter case (database rule) |
| `password` | Stored only as a slow one-way hash by Django |
| `email_verified_at` | When the inbox was proven; empty until then |
| `is_active` | Deactivated users cannot log in |
| `is_staff` / `is_superuser` | Platform staff access to Django Admin |
| `terms_accepted_at`, `terms_version` | When and which Terms were accepted; the version is set by the server, never the client |
| `last_login`, `created_at`, `updated_at` | Timestamps |

Deleting a user removes their memberships; audit events, keys they created, and invites they sent stay, with the user link emptied.

## State changes

| From | To | Triggered by |
| :--- | :--- | :--- |
| No account | Unverified | `register` |
| Unverified | Verified | `verify-email` with a valid, unexpired token (single use) |
| Logged out | Logged in | `login`, only if the email is verified |
| Logged in | Logged out | `logout`; a password reset ends **every** session; a password change ends every session **except the current one** |
| Exists | Deleted | `DELETE me` with the current password, when the user owns no non-archived workspace |

## Failure cases

| What goes wrong | What the caller sees | What the system does |
| :--- | :--- | :--- |
| Missing or wrong CSRF token | `403 CSRF_FAILED` | Nothing |
| Wrong password or inactive user | `401 INVALID_CREDENTIALS` (same message for both) | Counts toward the rate limit |
| Right password, email not verified | `403 EMAIL_NOT_VERIFIED` | Only checked **after** the password matches, so it reveals nothing to a guesser |
| Email already registered (any letter case) | `400 VALIDATION_ERROR` | Nothing |
| Bad or expired verification token | `400 INVALID_VERIFICATION_TOKEN` | Nothing |
| Bad or expired reset token | `400 INVALID_RESET_TOKEN` | Nothing |
| Deleting while owning an active workspace | `409 OWNER_OF_ACTIVE_WORKSPACES` | Nothing |
| Too many attempts | `429 RATE_LIMIT_EXCEEDED` | See limits below |
| Resend or reset for an unknown email | `200`, same as success | No email sent; nothing revealed |

**Rate limits:** login 5/minute per IP **and** per email; register 5/hour per IP; password reset 3/hour per IP and per email; reset confirm 5/hour per IP; verification resend 3/hour per IP and per email.

## Security and tenancy

- No workspace data here; workspace access is checked by [`../../architecture/tenancy.md`](../../architecture/tenancy.md).
- Every login form needs the CSRF token, which stops "login CSRF" (tricking a browser into logging in as the attacker).
- Responses never reveal whether an email has an account, except the duplicate-register error, which was a deliberate usability choice.
- Sessions live on the server, so logout and password reset take effect at once.
- Security checklist items: authentication, sessions, CSRF, rate limiting ([`../../development/security-guidelines.md`](../../development/security-guidelines.md)).

## How it works (concepts)

- **Two ways to log in** and **CSRF protection:** [concepts](../../development/concepts.md#foundations-m0). This feature is the session path.
- **Session storage:** sessions are read from Redis for speed and written to PostgreSQL too, so a Redis restart does not log everyone out.
- **Ending other sessions:** each session remembers a fingerprint of the password; when the password changes, old sessions no longer match and are rejected on their next request. A password change updates the current session's fingerprint so only that browser stays in.
- **Signed tokens:** verification and reset links carry a token signed with the server's secret and an expiry, so they cannot be forged or reused after the password or email changes.

## Decisions and rejected alternatives

| Decision | Why | Rejected alternatives | Record |
| :--- | :--- | :--- | :--- |
| Server-side sessions | Instant logout and revocation | Plunk's 7-day tokens plus a 1-hour cache (cannot be revoked); `djoser` (token-oriented) | [ADR-0002](../../architecture/decisions/0002-dashboard-auth-sessions.md) |
| Sessions in Redis backed by PostgreSQL | Fast and durable | Database only (slower); cache only (a restart logs everyone out) | ADR-0002 |
| Verify the email before the first login | Proves inbox ownership | Logging in straight after registering | — |
| Duplicate register returns an error | Clear for developers who forgot they signed up | Pretending it worked | — |
| Terms version set by the server | Clients cannot fake it | Client-sent version | — |
| Custom user with email login and UUID id | No unused username; case-insensitive uniqueness | Default Django user plus a profile table | ADR-0002 |

## Tests that prove it

- [x] CSRF bootstrap works and a CSRF failure returns the JSON error
- [x] Register lowercases the email, stamps the Terms, and blocks case-variant duplicates
- [x] Login requires a verified email; the verification token works only once and expires
- [x] Resend and reset never reveal whether an email exists
- [x] `me`, logout, and inactive-user rejection
- [x] Password change keeps the current session and ends others; reset ends all
- [x] Rate limits per IP and per email
- [x] Account deletion is blocked while owning a workspace and keeps audit history
- [x] Email uniqueness ignores letter case at the database level

## Where the code is

- Backend endpoints, rules, and rate limits (`throttles.py`): [`backend/apps/accounts/features/auth/`](../../../backend/apps/accounts/features/auth/)
- Backend model: [`backend/apps/accounts/models/user.py`](../../../backend/apps/accounts/models/user.py)
- Backend tests: [`backend/apps/accounts/tests/test_auth.py`](../../../backend/apps/accounts/tests/test_auth.py)
- Dashboard login, register, reset, verify, and account pages: [`frontend/src/modules/accounts/features/auth/`](../../../frontend/src/modules/accounts/features/auth/)
- Dashboard tests: [`frontend/src/modules/accounts/features/auth/__tests__/authPages.test.tsx`](../../../frontend/src/modules/accounts/features/auth/__tests__/authPages.test.tsx)

## Related

- Decisions: [ADR-0002](../../architecture/decisions/0002-dashboard-auth-sessions.md)
- Plunk's approach: [`../../research/plunk/workflows/authentication.md`](../../research/plunk/workflows/authentication.md)
- Frontend login flow: [`../../architecture/frontend/auth-and-routing.md`](../../architecture/frontend/auth-and-routing.md)
