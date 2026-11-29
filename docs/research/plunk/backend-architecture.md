- **Status:** snapshot
- **Last reviewed:** 2026-11-27
- **Owner:** unassigned
- **Inspected commit:** `7e18c178209c60b9fe130ba91b544871b91789d8` (branch `next`)

> **Not our design:** This is a snapshot of Plunk at the inspected commit. It is not our design. Do not treat it as such.

# Plunk Backend Architecture

`apps/api` uses **Express** decorated with `@overnightjs/core`, **Zod** (`@plunk/shared`) request validation, **Prisma** (`@plunk/db`), **Redis** (`ioredis`), and **BullMQ** queues.

## Layering Pattern

1. **Application bootstrap (`apps/api/src/app.ts:67-470`):** Configures raw-body capture for Stripe (`/webhooks/incoming/stripe`, `app.ts:72`), AWS SNS JSON header normalization (`x-amz-sns-message-type`, `app.ts:75-80`), `json({limit: '50mb'})`, `cookie-parser`, `helmet`, `requestIdMiddleware`, structured request logging (`databaseRequestLogger`), hybrid CORS (`publicApiPaths` wildcard `/v1` vs. allowlisted credentialed origins in `origins.ts`), and 19 controller instances (`app.ts:154-174`).
2. **Controllers (`apps/api/src/controllers/`):** Thin OvernightJS classes decorated with `@Controller`, HTTP method decorators, `@Middleware([...])`, and `@CatchAsync` (`utils/asyncHandler.ts`).
3. **Middleware (`apps/api/src/middleware/`):**
   - Authentication & CSRF origin guards in `auth.ts` (`isAuthenticated`, `requirePublicKey`, `requireSecretKey`, `requireAuth`, `requireEmailVerified`, `assertTrustedOrigin`).
   - Redis Lua token-bucket rate limiting (`rateLimit.ts`), database-backed idempotency (`idempotency.ts`), correlation IDs (`requestId.ts`), and `ApiRequest` DB logging (`requestLogger.ts`).
4. **Services (`apps/api/src/services/`):** Classes exposing static async methods wrapping Prisma queries, Redis cache lookups (`wrapRedis`, `Keys`), and queue producers (`QueueService`). Several services are large monoliths (e.g., `CampaignService.ts` ~1,600 lines, `WorkflowService.ts` ~1,444 lines, `SecurityService.ts` ~1,253 lines).
5. **Queues & Error Handling (`QueueService.ts`, `exceptions/index.ts`, `app.ts:211-397`):** `HttpException` subclasses and `ZodError` instances are converted by the global error handler into `{success: false, error: {code, message, statusCode, requestId, ...}, timestamp}`.

## Representative Request Lifecycles

### Dashboard Project Request (e.g. `GET /activity/stats`)

1. `apps/web` calls `network.fetch('GET', '/activity/stats')` attaching `next_token` cookie and `X-Project-Id` (`network.ts:35-50`).
2. `Activity.getStats` (`Activity.ts:64-75`) runs `[requireAuth, requireEmailVerified]` (`auth.ts:253-404`):
   - `parseJwt()` validates `Origin` (on writes) and verifies `next_token`.
   - `requireAuth` checks `X-Project-Id`, queries `MembershipService.getMembership(userId, projectId)` and `ProjectService.id(projectId)` via Redis/Postgres, rejects non-members (`403 PROJECT_ACCESS_DENIED`), blocks writes on disabled projects (`403 PROJECT_DISABLED`), and sets `res.locals.auth = {type: 'jwt', userId, projectId}`.
   - `requireEmailVerified` reads `UserService.id(userId)` (`Keys.User.id`).
3. Handler delegates `auth.projectId` to `ActivityService.getStats()` and returns `200` JSON.

### Developer Send Request (`POST /v1/send`)

1. Caller sends `POST /v1/send` with `Authorization: Bearer sk_*` and optional `Idempotency-Key`.
2. `Actions.send` (`Actions.ts:184-430`) runs `[requireSecretKey, sendRateLimit, idempotency]`:
   - `requireSecretKey` (`auth.ts:183-243`) resolves `ProjectService.secret(apiKey)`, sets `res.locals.auth = {type: 'apiKey', projectId}`, and blocks `POST` if `project.disabled`.
   - `sendRateLimit` evaluates `ratelimit:send:<projectId>` in Redis; `idempotency` claims `(projectId, key)` in `IdempotencyKey`.
3. Controller parses body via `ActionSchemas.send`, loads scoped `Template` if given (`{id, projectId}`), calls `DomainService.verifyEmailDomain(emailFrom, projectId)`, upserts each recipient (`ContactService.upsert`), renders 1st Liquid pass (`EmailService.format`), claims optional throttle (`ThrottleService`), calls `EmailService.sendTransactionalEmail()` (which checks `BillingLimitService.checkLimit`, inserts `Email` row as `PENDING`/`SCHEDULED`, and calls `QueueService.queueEmail`), and returns `200` synchronously.

*Detailed auth and tenancy flows are documented in [`workflows/authentication.md`](workflows/authentication.md) and [`workflows/authorization-and-tenancy.md`](workflows/authorization-and-tenancy.md).*

## How to Reproduce

Derived directly from `apps/api/src/app.ts`, `apps/api/src/middleware/auth.ts`, `apps/api/src/controllers/Actions.ts`, `apps/api/src/controllers/Activity.ts`, `apps/api/src/services/MembershipService.ts`, `apps/api/src/services/ProjectService.ts`, and `apps/api/src/services/EmailService.ts`.
