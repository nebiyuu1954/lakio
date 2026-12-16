- **Status:** accepted
- **Last reviewed:** 2026-12-14
- **Owner:** Nebiyu
- **Implementation:** partial

# Backend Technology Choices

What the backend uses for each job, why, and how Plunk does the same job. This is the agreed list: add a row before adopting a new tool. Detailed rules live in the linked docs; this file only names the choice.

Plunk was checked at commit `7e18c17` (2026-11-26), mostly `apps/api/package.json`, `apps/api/src/app.ts`, and `apps/api/src/middleware/`.

**Status:** **Built** (in the code now), **Planned** (chosen, arrives in the named milestone), **Open** (still a question; see the linked ID in [open questions](../../product/open-questions-and-risks.md)).

## Foundation

| Job | Lakio uses | Why | Plunk uses | Status |
| :--- | :--- | :--- | :--- | :--- |
| Language and web framework | Python 3.13, Django 5.2, Django REST Framework | Batteries included (admin, sessions, migrations, security middleware); mature for money and multi-tenant apps ([ADR-0004](../decisions/0004-api-framework.md)) | TypeScript, Express 5 with OvernightJS controllers | Built |
| Code layout | One Django project split into apps (`accounts`, `mail`, `billing`) that talk only through facades | One deploy, clear boundaries ([ADR-0001](../decisions/0001-modular-monolith.md), [`application-structure.md`](application-structure.md)) | One API app plus shared packages; large service classes | Built |
| Database | PostgreSQL 16 | Row locking, partial unique rules, case-insensitive uniqueness, arrays; money needs strong transactions | PostgreSQL | Built |
| Database access | Django ORM and migrations | Comes with Django; migrations are checked in CI | Prisma (`packages/db`) | Built |
| Settings and secrets | `django-environ` reading `.env` | One place for settings; missing keys fail at start ([IN-6](../../product/open-questions-and-risks.md#m5-ops--abuse) asks about stricter checks) | `dotenv` | Built |
| Package manager | `uv` with a lock file | Fast and reproducible installs | npm workspaces | Built |

## Who you are and what you may do

| Job | Lakio uses | Why | Plunk uses | Status |
| :--- | :--- | :--- | :--- | :--- |
| Dashboard login | Django server sessions stored in Redis and PostgreSQL; `HttpOnly`, `SameSite=Lax` cookie, 7 days | Logout and password reset take effect at once ([ADR-0002](../decisions/0002-dashboard-auth-sessions.md), [`auth.md`](../../features/accounts/auth.md)) | A signed 7-day token in a cookie (`jsonwebtoken`); cannot be revoked early | Built |
| Forged-request protection (CSRF) | Django's CSRF token, also on logged-out forms | Industry standard for cookie logins | Checks the `Origin` header on writes (`assertTrustedOrigin`) | Built |
| Passwords | Django's default slow password hash | Safe default, upgraded automatically by Django | `bcrypt` | Built |
| API keys for programs | `lk_live_` / `lk_test_` keys stored only as keyed hashes with a rotatable pepper | A database leak exposes no working keys ([ADR-0007](../decisions/0007-api-key-lookup-and-sandbox-keys.md), [`api-keys.md`](../../features/accounts/api-keys.md)) | Plain `sk_`/`pk_` keys stored on the project | Built |
| Permissions | DRF permission classes checking the member's role (five roles) per action | Exact rules per role ([role table](../tenancy.md#who-may-do-what)) | Membership check in middleware; simpler roles | Built |
| Keeping workspaces apart | Workspace id in the URL; every query through `.for_workspace()`; automatic test over every model | Each tab works on its own workspace; one missing filter is caught by tests ([`tenancy.md`](../tenancy.md)) | `X-Project-Id` header chosen from browser storage | Built |
| Rate limits (dashboard) | DRF throttles counted in Redis, per IP and per email | Built into DRF; stops password guessing | Redis token bucket written in Lua (`rateLimit.ts`) | Built |
| Rate limits (`/v1`) | Per-key and per-workspace limits in Redis, with standard headers | Protects shared SES capacity ([DX-5](../../product/open-questions-and-risks.md#m5-ops--abuse), [WK-2](../../product/open-questions-and-risks.md#m2-reliable-delivery)) | Same Redis token bucket per project | Planned M2–M5 |

## The API contract

| Job | Lakio uses | Why | Plunk uses | Status |
| :--- | :--- | :--- | :--- | :--- |
| Checking requests | DRF serializers | Lives next to the view, feeds the API schema | Zod schemas in a shared package | Built |
| API description | OpenAPI generated from the code by `drf-spectacular`; Swagger and Redoc pages | The dashboard's TypeScript types are generated from it, so a breaking change fails the build ([`conventions.md`](conventions.md#api-documentation-endpoints)) | Shared TypeScript type packages; no generated schema | Built |
| Error format | `{code, message, details, request_id}` for every error | One way to handle errors everywhere ([`conventions.md`](conventions.md#error-format)) | `{success: false, error: {code, message, statusCode, requestId}, timestamp}` | Built |
| Request ids | Middleware gives every request an id, returned in errors and logs | A customer can quote it to support | Same idea (`requestId.ts`) | Built |
| Pagination | Page numbers with a total count: 25 per page, at most 100 | Dashboard can show totals and jump to a page ([`conventions.md`](conventions.md#lists-and-pagination)) | Cursor pagination (`cursor` = time + id), default 20, at most 100 | Built; [DX-6](../../product/open-questions-and-risks.md#m3-developer-experience) asks about huge lists |
| Filtering | Simple query parameters per endpoint (for example `?action=`); `django-filter` is installed for richer lists | Small and explicit now; a standard tool when lists grow | Hand-written query parsing, with a `search` parameter | Built (simple) |
| Repeated requests (idempotency) | `Idempotency-Key` stored in PostgreSQL with the message; a retry gets the first answer back for 24 hours | No double sends on retries ([ADR-0020](../decisions/0020-idempotency-replays-the-original-response.md)) | `IdempotencyKey` table, returns `409` on repeats | Built (M2) |
| API surfaces | Dashboard on `/api/*`; customers on `/v1/*` with its own schema | Customers' docs never show dashboard routes | One API, with `/v1` for public calls | Built (`/v1` from M1) |
| CORS | None needed: the dashboard shares Django's address; `/v1` is called from servers | Fewer settings to get wrong | Open CORS for `/v1`, allowlist for the dashboard | Built |

## Background work and outside services

| Job | Lakio uses | Why | Plunk uses | Status |
| :--- | :--- | :--- | :--- | :--- |
| Background jobs | Celery with Redis; jobs queued only after the database commit; PostgreSQL stays the source of truth | Mature Python standard ([ADR-0006](../decisions/0006-background-jobs.md); acceptance is [WK-0](../../product/open-questions-and-risks.md#m1-first-email)) | BullMQ with Redis | Planned M1 |
| Scheduled sweeps | Celery beat | Same tool as the jobs ([WK-4](../../product/open-questions-and-risks.md#m2-reliable-delivery)) | BullMQ repeatable jobs | Planned M2 |
| Cache | Redis through Django's cache | Sessions, throttles, short-lived data | Redis (`ioredis`) | Built |
| Sending email | Amazon SES v2 through the AWS SDK for Python (`boto3`) | Cheapest reliable sending at scale ([EM-4](../../product/open-questions-and-risks.md#m1-first-email)) | Amazon SES (`@aws-sdk/client-ses`) | Planned M1 |
| Delivery events | SES → SNS → a signed HTTPS endpoint, applied on the `feedback` queue | Bounces and complaints arrive in seconds ([ADR-0022](../decisions/0022-ses-feedback-through-signed-sns.md)) | SNS webhook, applied in the request | Built (M2) |
| File storage | Private S3-compatible storage (MinIO locally) through `boto3`; no public links | Files never sit in the database ([ADR-0027](../decisions/0027-attachments-in-private-object-storage.md)) | S3 client plus `multer` uploads | Built (M2: attachments) |
| Outbound webhooks | "Standard Webhooks" signatures with retries | A public, documented format ([DX-2](../../product/open-questions-and-risks.md#m3-developer-experience)) | Signed webhooks from workflows | Planned M3 |
| Staff tools | Django Admin | Free, secure staff screens for review, top-ups, and pausing | Not checked | Built (basic) |

## Running and watching it

| Job | Lakio uses | Why | Plunk uses | Status |
| :--- | :--- | :--- | :--- | :--- |
| Security headers | Django's security and clickjacking middleware | Built in | `helmet` | Built |
| Logs | Python logging with the request id | Standard and simple | `signale` and `morgan` logs, plus every API request saved to the database | Built (basic) |
| API request log | Saved per `/v1` call, written after the response | Customers can debug their own calls ([DX-4](../../product/open-questions-and-risks.md#m3-developer-experience)) | Saved for every request (`requestLogger.ts`) | Planned M3 |
| Error tracking | Sentry | Alerts with full context | Not checked | Planned M5 |
| Hosting | One Contabo server in Germany with Docker Compose | Simple and cheap for v1 ([IN-1](../../product/open-questions-and-risks.md#m5-ops--abuse)) | Docker image and Compose | Decided |
| Tests and checks | `pytest` on real PostgreSQL; `ruff`, `mypy`, `import-linter` | See [`standards-and-testing.md`](../../development/standards-and-testing.md) | Vitest | Built |
