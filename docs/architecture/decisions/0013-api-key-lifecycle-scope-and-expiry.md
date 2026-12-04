- **Status:** accepted
- **Last reviewed:** 2026-12-04
- **Owner:** Nebiyu

# ADR-0013: API Key Lifecycle, Scope, Expiry & Audit Semantics

- **Status:** Accepted (extends [ADR-0007](0007-api-key-lookup-and-sandbox-keys.md) and [ADR-0011](0011-suspended-workspace-recovery-and-archiving.md))
- **Date:** 2026-12-04

## Context

The `accounts` API Keys feature shipped with key management endpoints and `ApiKeyAuthentication`, but the cleanup audit found that the plan, feature docs, and implementation told different stories about archived reads, expiry, scopes, revoke authority, audit denials, and live-key creation.

This ADR records the accepted product decisions. It also marks which decisions are implemented today and which still require code changes, so documentation does not claim behavior that does not exist.

## Decision

### 1. Archived workspaces remain readable

- `GET /api/workspaces/{workspace_id}/api-keys` remains available on `ARCHIVED` for members with `api_keys:list`.
- `POST` and `DELETE` return `403 WORKSPACE_DISABLED`.
- **Implementation status:** implemented.

### 2. Expiry is user-selectable; no expiry is the default

- `POST /api/workspaces/{workspace_id}/api-keys` accepts an optional `expires_in_days` integer from `1` to `3650`.
- Omitting `expires_in_days` or sending `null` creates a key that never expires. This is the default.
- The dashboard offers `30`, `60`, and `90` day presets, a custom day count (`1`–`3650`), and **No expiry (default)**.
- Clients never send `expires_at`; the server computes `expires_at = timezone.now() + timedelta(days=expires_in_days)`.
- The list response keeps `expires_at`; the dashboard shows an `Expires` column and an `Expired` badge once the timestamp passes.
- Expired keys fail authentication with the same `401 INVALID_API_KEY` as revoked or unknown keys.
- **Implementation status:** implemented in the API, dashboard, endpoint tests, and component tests.

### 3. Scopes are combinable; `full_access` is a superset

- A key may carry `sending_access`, `full_access`, or both.
- `full_access` means send plus manage domains and webhooks.
- No validation rejects a key that carries both scopes.
- Authorization treats `full_access` as sufficient for sending.
- **Implementation status:** API and UI allow both scopes; `mail` enforcement is pending.

### 4. Live keys may be minted before `ACTIVE`

- `lk_live_` creation is allowed in `SANDBOX` and `PENDING_REVIEW` as long as the workspace is not disabled.
- External AWS SES dispatch still requires `workspace.status == ACTIVE`.
- **Implementation status:** creation implemented; live-send gate pending `mail`.

### 5. Only `ADMIN`/`OWNER` may revoke

- `OWNER` and `ADMIN` may revoke any key.
- `DEVELOPER` may list and create `sending_access` keys but cannot revoke any key, including keys it created.
- Creation authority is unchanged: `DEVELOPER` keeps `sending_access` creation because day-to-day integration work needs it; revocation is an administrative security action.
- **Implementation status:** implemented in the API, RBAC UI, endpoint tests, and component tests.

### 6. Archived API Keys tab stays visible read-only

- An `ARCHIVED` workspace keeps the Settings -> API Keys tab visible to roles with `api_keys:list`, with create and revoke disabled.
- **Implementation status:** implemented.

### 7. Revoked keys are retained indefinitely for v1

- Revoked keys stay in the list with `revoked_at` set.
- No pruning, hiding, or retention policy is added in v1.
- **Implementation status:** implemented.

### 8. `last_used_at` updates on successful authentication, throttled

- Any successful `ApiKeyAuthentication` refreshes `last_used_at`.
- Writes are throttled to at most once per 5 minutes.
- **Implementation status:** implemented.

### 9. Audit successful and denied attempts now

- Successful management writes record `api_key.created` and `api_key.revoked`.
- Denied management attempts record `api_key.create_denied` and `api_key.revoke_denied` in the workspace `AuditEvent` trail.
- Denials covered now: wrong role, `SUSPENDED` create, and `ARCHIVED` write. Metadata records the canonical reason, workspace status, and safe request context such as requested environment/scopes or key ID.
- Failed bearer authentication has no resolved workspace, so it cannot be an `AuditEvent`; it stays separate structured security logging when `/v1/*` lands.
- Audit metadata must never contain raw secrets, `key_hash`, or bearer tokens.
- **Implementation status:** implemented; endpoint tests cover role, lifecycle, and denial-audit rows.

### 10. Resolve keys at authentication; enforce lifecycle at the endpoint

- `ApiKeyAuthentication` resolves the key and workspace.
- Workspace lifecycle and status checks happen at the endpoint (and later in the live-send path), not by rejecting the key during authentication.
- **Implementation status:** implemented.

### 11. API keys are for `/v1/*`, not dashboard `/api/*`

- Dashboard `/api/*` endpoints remain session-only.
- API keys are reserved for public `/v1/*` routes.
- **Implementation status:** implemented; public `/v1/*` routes await `mail`.

### 12. Documentation freshness

- Architecture docs carry `Implementation: implemented | partial | design`, a named owner, and an ISO `Last reviewed` date.
- `Nebiyu` is the sole owner of project docs; there are no area owners.
- The `docs/README.md` inventory must match each file's header.
- `backend/scripts/check_docs.py` enforces headers, ownership, ISO dates, architecture implementation banners, and inventory coverage. It runs as the 8th gate in `backend/scripts/check.py`.
- The root `check.py` is the single command that runs the backend gates and `frontend/npm run check`.
- **Implementation status:** implemented.

## Consequences

- **Positive:** the API, dashboard, tests, and docs now agree on expiry, revoke authority, and denied-attempt auditing; operators can set credential lifetime without shell access, and unauthorized management attempts are visible in the workspace audit trail.
- **Negative:** failed bearer authentication still needs a separate structured-logging design because it has no workspace; very short custom expiries can surprise integrators, so the UI explains that expired keys stop immediately.
- **Security:** only `OWNER`/`ADMIN` can revoke, denied attempts are auditable without storing secrets, and expired keys cannot authenticate. Failed authentication events must stay rate-limited and must not leak whether a key exists.

## Alternatives Considered

- **Keep docs matched only to current code:** rejected because the accepted decisions are the target behavior and would remain invisible.
- **Require every key to expire:** rejected because internal integrations and long-lived server credentials need a no-expiry option; no expiry stays the default and revocation remains available.
- **Offer only fixed `30`/`60`/`90` presets:** rejected because teams have different rotation windows; a validated custom count (`1`–`3650`) keeps the contract flexible without accepting arbitrary ISO timestamps.
- **Accept a client-supplied `expires_at`:** rejected because server-computed expiry avoids timezone/skew bugs and keeps one integer contract.
- **Reject a key that carries both scopes:** rejected by decision `3b`; `full_access` is a superset, so both is redundant but valid.
- **Require `ACTIVE` before minting `lk_live_`:** rejected by decision `4a`; teams need to prepare deployment before approval.
- **Hide the API Keys tab on archived workspaces:** rejected by decision `6a`; read-only history is useful for audit.
- **Prune revoked keys:** rejected by decision `7a`; v1 has no retention policy and history is useful.

## Links to Affected Docs

- [ADR-0007: Direct `key_hash` Lookup & Sandbox Keys](0007-api-key-lookup-and-sandbox-keys.md)
- [ADR-0011: Suspended Recovery & Archiving](0011-suspended-workspace-recovery-and-archiving.md)
- [`../backend/authentication.md`](../backend/authentication.md)
- [`../backend/authorization-and-tenancy.md`](../backend/authorization-and-tenancy.md)
- [`../../features/accounts/api_keys/overview.md`](../../features/accounts/api_keys/overview.md)
- [`../../features/accounts/api_keys/request-response.md`](../../features/accounts/api_keys/request-response.md)
- [`../../features/accounts/api_keys/browser-verification.md`](../../features/accounts/api_keys/browser-verification.md)
