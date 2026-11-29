- **Status:** snapshot
- **Last reviewed:** 2026-11-27
- **Owner:** unassigned
- **Inspected commit:** `7e18c178209c60b9fe130ba91b544871b91789d8` (branch `next`)

> **Not our design:** This is a snapshot of Plunk at the inspected commit. It is not our design. Do not treat it as such.

# Plunk Authentication Workflows

Plunk runs two independent authentication planes: **cookie-carried JWTs** for dashboard users and **Bearer plaintext API keys** for developer/integration callers.

## Dashboard / User Authentication

- **Password hashing (`apps/api/src/services/AuthService.ts:5-37`):** Uses `bcrypt` with `10` salt rounds (`generateHash`, `verifyHash`, `verifyCredentials`).
- **Turnstile bot check (`apps/api/src/services/TurnstileService.ts:15-54`):** Invoked in `Auth.login` (`Auth.ts:42`) and `Auth.signup` (`Auth.ts:85`). Passes when `!TURNSTILE_ENABLED`, otherwise posts to Cloudflare `siteverify` (`10s` timeout, max `2048`-char token) and fails closed on network error/timeout.
- **Signup (`POST /auth/signup`, `Auth.ts:72-169`):** Honors `DISABLE_SIGNUPS`; optionally runs `EmailVerificationService.verifyEmail()` (`VERIFY_EMAIL_ON_SIGNUP=true`, `EmailVerificationService.ts:57-100`) to block disposable domains, `+` aliases, and invalid MX/NS domains; creates `User` (`type: 'PASSWORD'`, `emailVerified: !PLUNK_ENABLED`); caches `Keys.User.id` for `3600s`; sends verification token (`32` random hex bytes, `3600s` Redis TTL) if `PLUNK_ENABLED`; sets `next_token`.
- **Login (`POST /auth/login`, `Auth.ts:37-70`):** Looks up user via `UserService.email()` (`Keys.User.email`), checks `AuthService.verifyCredentials()`, caches `Keys.User.id` for `3600s` (`REDIS_ONE_MINUTE * 60`), signs a `168h` JWT `{id}` (`auth.ts:45-49`), and sets `next_token`.
- **Cookie & CSRF (`UserService.ts:22-64, 120-132`, `auth.ts:73-105`, `origins.ts:7-18`):** `next_token` uses `httpOnly: true`, `7d` expiry, `path: '/'`, `secure: isHttps`, `sameSite: isHttps && !isDashboardSameSite() ? 'none' : 'lax'`, and `tldts` PSL registrable domain. `parseJwt` (`auth.ts:89-105`) calls `assertTrustedOrigin()`, rejecting browser non-`GET/HEAD/OPTIONS` calls with disallowed `Origin`.
- **Logout (`POST /auth/logout`, `Auth.ts:171-179`):** Enforces `assertTrustedOrigin()`, overwrites `next_token` with `''` expiring immediately. No server-side JWT revocation exists.
- **Email verification & password reset (`Auth.ts:192-345`, `Users.ts:78-133`, `constants.ts:180-186`):**
  - Verification tokens (`3600s` TTL, rate-limited `3/hr` per `userId`); `requireEmailVerified` (`auth.ts:363-404`) gates dashboard/project routes (`DELETE /users/@me` exempt per `Users.ts:135-145`).
  - Password reset (`3/hr` per email, non-enumerating `200`, `PASSWORD` users only) deletes `Keys.User.id` on reset completion (`Auth.ts:342`) **without deleting `Keys.User.email`**; authenticated `Users.changePassword` (`5/15m`, `Users.ts:78-133`) bypasses Redis reads and deletes both keys.
- **OAuth (`Oauth/Google.ts:21-112`, `Oauth/Github.ts:21-123`, `Oauth/state.ts:6-45`):** Uses 32-byte `oauth_state` cookie (`httpOnly`, `SameSite=Lax`, `10m` TTL) verified with `timingSafeEqual`; sets `emailVerified: true` and `type: 'GOOGLE_OAUTH' | 'GITHUB_OAUTH'`; rejects mismatched auth methods (`user.type !== ...`). Note `Github.ts:81` selects `emails.find(e => e.primary)` without checking `e.verified`.

### Dashboard Login Sequence

```mermaid
sequenceDiagram
    autonumber
    participant Browser as apps/web (login.tsx)
    participant API as apps/api (Auth.ts & Users.ts)
    participant CF as Cloudflare Turnstile
    participant Redis as Redis Cache
    participant PG as PostgreSQL

    Browser->>API: POST /auth/login {email, password, captchaToken}
    API->>CF: siteverify (if TURNSTILE_ENABLED)
    CF-->>API: {success}
    API->>Redis: GET account:<email> (UserService.email)
    alt Cache Miss
        API->>PG: SELECT * FROM users WHERE LOWER(email)=...
        API->>Redis: SET account:<email> (EX 60s)
    end
    API->>API: bcrypt.compare(password, user.password)
    API->>Redis: SET account:id:<user.id> (EX 3600s)
    API-->>Browser: 200 + Set-Cookie: next_token=<168h JWT> (HttpOnly)
    Browser->>API: GET /users/@me (Cookie: next_token)
    API->>API: parseJwt() -> requireEmailVerified
    API-->>Browser: 200 {id, email, type, emailVerified, emailVerificationRequired}
```

## Developer API Authentication

- **Keys (`schema.prisma:46-47`, `Users.ts:231-232, 286-287`):** One `pk_<64 hex>` public key and one `sk_<64 hex>` secret key per `Project`, generated via `randomBytes(32)` and stored **plaintext** in `Project.public` and `Project.secret` (`@unique`).
- **Enforcement (`auth.ts:114-307`):**
  - `requirePublicKey`: `pk_*` keys accepted strictly on `POST /v1/track` (`Actions.ts:57-59`).
  - `requireSecretKey`: `sk_*` keys required on `POST /v1/send` (`Actions.ts:184-187`) and `POST /v1/verify` (`Actions.ts:470-472`).
  - `requireAuth`: accepts `Bearer sk_*` (or JWT + `X-Project-Id`); API keys bypass `requireEmailVerified` (`auth.ts:367-369`) and `requireAdminAccess` (`Domains.ts:41, 140`).
  - Disabled projects (`project.disabled`) block `POST/PUT/PATCH/DELETE` with `403 PROJECT_DISABLED` (`auth.ts:157-168, 226-237, 293-304`).
- **Key Rotation Gap (`Users.ts:275-313`):** Regenerating keys overwrites PostgreSQL without deleting Redis keys `project:secret:*` or `project:public:*`, leaving old keys valid up to the `60s` cache TTL.

### `POST /v1/send` Authentication Sequence

```mermaid
sequenceDiagram
    autonumber
    participant Client as Developer Backend / SMTP / MCP
    participant Auth as requireSecretKey (auth.ts)
    participant RL as sendRateLimit (rateLimit.ts)
    participant Idem as idempotency (idempotency.ts)
    participant Redis as Redis
    participant PG as PostgreSQL
    participant Actions as Actions.send (Actions.ts)

    Client->>Auth: POST /v1/send (Authorization: Bearer sk_*, Idempotency-Key?)
    Auth->>Redis: GET project:secret:<sk>
    alt Cache Miss
        Auth->>PG: SELECT * FROM projects WHERE secret=<sk>
        Auth->>Redis: SET project:secret:<sk> (EX 60s)
    end
    alt !project -> 401 INVALID_API_KEY | project.disabled -> 403 PROJECT_DISABLED
    end
    Auth->>Auth: res.locals.auth = {type: 'apiKey', projectId}
    Auth->>RL: EVAL token bucket ratelimit:send:<projectId> (fail-open if Redis fails)
    RL->>Idem: Claim (projectId, key) in IdempotencyKey (409 on P2002)
    Idem->>Actions: Domain verify -> Upsert contact -> Create Email -> Enqueue BullMQ
    Actions-->>Client: 200 {success: true, data: {emails, timestamp}}
```

## How to Reproduce

Inspected in `apps/api/src/controllers/Auth.ts`, `apps/api/src/controllers/Users.ts`, `apps/api/src/controllers/Oauth/*.ts`, `apps/api/src/controllers/Actions.ts`, `apps/api/src/middleware/{auth,rateLimit,idempotency}.ts`, `apps/api/src/services/{AuthService,UserService,ProjectService,TurnstileService,EmailVerificationService}.ts`, and `packages/db/prisma/schema.prisma`.
