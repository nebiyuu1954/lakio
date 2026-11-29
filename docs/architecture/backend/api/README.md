- **Status:** planned
- **Last reviewed:** 2026-11-27
- **Owner:** unassigned

> **Placeholder (`[PLACEHOLDER]`):** Detailed REST endpoint specifications and serializer conventions are deferred until endpoint design begins. See [ADR-0004](../../decisions/0004-api-framework.md) for the accepted DRF framework choice.

# API Conventions & Surfaces

## Planned Contents

- **API Versioning Strategy:** URL versioning policy separating public developer endpoints (`/v1/...`) from dashboard endpoints (`/api/workspaces/<uuid:workspace_id>/...` or unified versioning scheme), plus deprecation rules.
- **Standard Error Envelope:** Exact DRF exception handler specification emitting `{code, message, details, request_id}` cleanly across validation, auth, permission, idempotency, and throttle errors.
- **Pagination & Filtering:** Default cursor vs. page-number pagination rules per resource volume and `django-filter` query parameter conventions.
- **Authentication & Permission Matrix per Surface:** Exact DRF `authentication_classes`, `permission_classes`, and `throttle_classes` assigned to public `/v1/*`, dashboard `/workspaces/*`, unauthenticated public links, and external webhooks.
- **Two-Surface CORS Policy:** Wildcard `*` CORS (no cookies/credentials) for public `/v1/*` routes vs. strictly credentialed same-site/allowlisted origins for dashboard routes.
- **Bootstrap & Health Endpoints (`GET /config`, `GET /health`):** Unauthenticated `/config` returning frontend capability flags (signups enabled, S3 uploads, SMTP domain/ports, SES region) and `/health` readiness check.
- **Public Unsubscribe & Preference Endpoints:** Rate-limit-exempt `POST /unsubscribe/:id` (RFC 8058 one-click returning `200` even on unknown IDs to prevent retries/enumeration), `GET /unsubscribe/:id` redirect to the frontend preference page, and opaque-UUID public preference endpoints.
- **Operational `ApiRequest` Logging:** Developer-facing request/response troubleshooting logs (method, path, status, duration, `request_id`, error code) separate from security `AuditEvent`s, skipping noisy `/health`, `/config`, and session-polling routes.

## Open Questions

1. **Dashboard URL prefix:** Should dashboard endpoints share `/v1/workspaces/<uuid>/...` or live under a separate `/dashboard/` prefix so public OpenAPI client SDKs exclude internal account UI routes? *(Rationale: Separating SDK generation schemas from internal UI endpoints keeps developer client SDKs clean.)*
2. **Envelope structure for success payloads:** Should DRF responses return unwrapped resource JSON (DRF default) or a `{data, meta}` wrapper across both dashboard and `/v1/*` surfaces? *(Rationale: Freezing response envelopes before building endpoints prevents inconsistent frontend and SDK deserializers.)*
3. **Pagination default per resource:** Which high-growth endpoints (`messages`, `contacts`, `events`) require cursor pagination from day one versus standard page-number pagination? *(Rationale: Offset pagination degrades severely on million-row message tables, as noted in Plunk.)*
4. **Public vs. Dashboard OpenAPI split:** Will `drf-spectacular` emit two separate OpenAPI specs (Public Developer API vs. Full Platform API) or tag-filter one schema? *(Rationale: External SDK consumers should not generate types for private admin/billing UI routes.)*
5. **Rate-limit headers:** Which standard headers (`RateLimit-Limit`, `RateLimit-Remaining`, `Retry-After`) must custom DRF throttles emit, and when are throttles enabled in local/CI environments? *(Rationale: SDK retry behavior relies on deterministic header names across environments.)*
6. **`ApiRequest` log scope & retention:** Which routes are logged to `ApiRequest` vs. skipped, should logging run asynchronously/post-response, and is a 30-day retention window sufficient? *(Rationale: Logging every `/users/@me` or `/health` call floods PostgreSQL without helping developers debug `/v1/*` sends.)*

This document will be promoted to `draft` when: the first vertical slice (`accounts` workspace & API key endpoints) API contract is designed.
