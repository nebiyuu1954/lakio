- **Status:** accepted
- **Last reviewed:** 2026-12-04
- **Owner:** Nebiyu

# Scoped API Keys & Key Authentication (`accounts/features/api_keys/`)

Implements Lakio's programmatic credential plane: minting, listing, and revoking hashed scoped API keys (`lk_live_` / `lk_test_`), plus the DRF `ApiKeyAuthentication` class every public `/v1/*` request relies on ([ADR-0007](../../../architecture/decisions/0007-api-key-lookup-and-sandbox-keys.md), [ADR-0010](../../../architecture/decisions/0010-lakio-naming-and-key-prefixes.md), [ADR-0011](../../../architecture/decisions/0011-suspended-workspace-recovery-and-archiving.md), [ADR-0013](../../../architecture/decisions/0013-api-key-lifecycle-scope-and-expiry.md), [ADR-0005](../../../architecture/decisions/0005-tenancy-model.md)). For the table itself see [`database-design.md`](../../../architecture/backend/database-design.md); for the auth-plane rules see [`authentication.md`](../../../architecture/backend/authentication.md).

> **Implementation status (2026-12-04):** Implemented and tested. Keys accept optional `expires_in_days` (`1`–`3650`; omit or `null` = never), the dashboard offers no-expiry/30/60/90/custom choices and shows an `Expires` column plus `Expired` badge, only `OWNER`/`ADMIN` may revoke, and denied management attempts write `api_key.create_denied` / `api_key.revoke_denied` audit rows. Endpoint coverage lives in `backend/apps/accounts/tests/test_api_keys.py`; the manual browser checklist remains available but is not the acceptance gate.

## What This Feature Does

1. **Key management endpoints ([views.py](../../../../backend/apps/accounts/features/api_keys/views.py)):**
   - `POST /api/workspaces/{workspace_id}/api-keys` (`OWNER`/`ADMIN`/`DEVELOPER` for `sending_access`; `OWNER`/`ADMIN` only for `full_access`) trims the label, mints `lk_live_` / `lk_test_` + 32 hex characters, stores only `HMAC-SHA256(pepper, raw_key)` with the current `pepper_version`, logs `api_key.created`, and reveals the raw `secret` **once**. `expires_in_days` is optional (`1`–`3650`); omit it or send `null` for a key that never expires, and the server computes `expires_at`. A key may carry both `sending_access` and `full_access`; `full_access` is a superset that includes sending ([ADR-0013](../../../architecture/decisions/0013-api-key-lifecycle-scope-and-expiry.md) decisions 2 and 3).
   - `GET /api/workspaces/{workspace_id}/api-keys` (`OWNER`/`ADMIN`/`DEVELOPER`) lists key metadata (`prefix`, `scopes`, `last_used_at`, `expires_at`, `revoked_at`) and never returns `key_hash` or a raw secret. The list stays available read-only on `ARCHIVED` workspaces ([ADR-0013](../../../architecture/decisions/0013-api-key-lifecycle-scope-and-expiry.md) decision 1).
   - `DELETE /api/workspaces/{workspace_id}/api-keys/{key_id}` returns `204 No Content`, is idempotent on repeats, returns `404` for foreign workspace IDs, sets `revoked_at`/`revoked_by`, and logs `api_key.revoked` with `metadata.during_status`. Only `OWNER`/`ADMIN` may revoke any key ([ADR-0013](../../../architecture/decisions/0013-api-key-lifecycle-scope-and-expiry.md) decision 5). It sets `allow_when_suspended = True` so leaked keys can be contained while a workspace is `SUSPENDED` ([ADR-0011](../../../architecture/decisions/0011-suspended-workspace-recovery-and-archiving.md)).
2. **RBAC ([services.py](../../../../backend/apps/accounts/features/api_keys/services.py)):**
   - `DEVELOPER`+ may mint `sending_access` keys; only `ADMIN`/`OWNER` may mint `full_access` keys (`403 INSUFFICIENT_ROLE`, listing `details.required_roles`).
   - Only `ADMIN`/`OWNER` may revoke any key, including a `sending_access` key created by a `DEVELOPER` ([ADR-0013](../../../architecture/decisions/0013-api-key-lifecycle-scope-and-expiry.md) decision 5).
   - `VIEWER` and `ACCOUNTANT` cannot list, mint, or revoke keys (`403 PERMISSION_DENIED`).
   - Denied role and lifecycle attempts write `api_key.create_denied` / `api_key.revoke_denied` audit rows with the reason and safe request context ([ADR-0013](../../../architecture/decisions/0013-api-key-lifecycle-scope-and-expiry.md) decision 9).
3. **`ApiKeyAuthentication` ([authentication.py](../../../../backend/apps/accounts/features/api_keys/authentication.py)):**
   - Requires the `Bearer` scheme and an `lk_live_` / `lk_test_` prefix; anything else with a bearer header is `401 INVALID_API_KEY`.
   - Computes `HMAC-SHA256` across every active `SERVER_PEPPERS` entry, looks up `key_hash` with `select_related("workspace")`, then calls `ApiKey.is_active(at=now)` to reject revoked or expired keys with the same `401` so failures never leak key state. The current query does not add `revoked_at` / `expires_at` SQL predicates.
   - Attaches the resolved `ApiKey` to `request.auth` (returning `None` for `request.user`) so [`IsWorkspaceMember`](../../../../backend/apps/accounts/permissions.py) resolves `ApiKey.to_workspace_ctx()` and enforces the workspace's `is_disabled` state.
   - Refreshes `last_used_at` at most once per 5 minutes so hot send paths never write on every request.
   - Allows `lk_live_` creation before `ACTIVE`; only external AWS SES dispatch requires `workspace.status == ACTIVE` ([ADR-0013](../../../architecture/decisions/0013-api-key-lifecycle-scope-and-expiry.md) decision 4).

## Decisions & Rejected Alternatives

| Decision | Why We Chose It | Rejected Alternative |
| :--- | :--- | :--- |
| **Reveal the raw `secret` exactly once, on `201`** | Matches [ADR-0007](../../../architecture/decisions/0007-api-key-lookup-and-sandbox-keys.md): the server keeps only `key_hash`, so a lost key is replaced, never recovered. | Storing plaintext or re-revealing on read (Plunk's `sk_*` on `Project`, which leaks to every `MEMBER`). |
| **`401 INVALID_API_KEY` for bad, revoked, and expired keys** | One indistinguishable failure prevents key-state enumeration. | Distinct `410`/`403` codes that confirm whether a guessed key exists. |
| **`404` for foreign workspace key IDs** | Consistent with [ADR-0005](../../../architecture/decisions/0005-tenancy-model.md) cross-tenant rules; returning `403` would confirm the key exists. | `403` on foreign `key_id`. |
| **`allow_when_suspended` on revoke only** | Containment during `SUSPENDED` without re-opening minting for an unvetted workspace ([ADR-0011](../../../architecture/decisions/0011-suspended-workspace-recovery-and-archiving.md)). | Allowing key creation while suspended (lets a suspended tenant mint new credentials). |
| **5-minute `last_used_at` refresh window** | Keeps a useful "last used" signal without write amplification on every `/v1` call. | Writing `last_used_at` on every authenticated request. |
| **Archived workspaces keep read-only key history** | Owners can audit credentials after closure without reopening writes ([ADR-0013](../../../architecture/decisions/0013-api-key-lifecycle-scope-and-expiry.md) decision 1). | Returning `403` for `GET` and hiding the history. |
| **Expiry is user-selectable; no expiry is the default** | Integrators can choose `30`/`60`/`90` days, a custom `1`–`3650` day count, or no expiry; the server computes `expires_at` from `expires_in_days` ([ADR-0013](../../../architecture/decisions/0013-api-key-lifecycle-scope-and-expiry.md) decision 2). | Requiring every key to expire, or accepting client-supplied `expires_at` timestamps. |
| **Both scopes are allowed; `full_access` is a superset** | Lets a key carry every permission it needs without a second key; sending checks accept either scope ([ADR-0013](../../../architecture/decisions/0013-api-key-lifecycle-scope-and-expiry.md) decision 3). | Rejecting `["sending_access", "full_access"]` as redundant. |
| **Only `ADMIN`/`OWNER` revoke keys** | Security response and offboarding stay with workspace administrators; audit records the actor ([ADR-0013](../../../architecture/decisions/0013-api-key-lifecycle-scope-and-expiry.md) decision 5). | Letting any `DEVELOPER` revoke a sending key. |
| **Audit denied management attempts now** | Wrong-role and disabled-workspace attempts become visible in the workspace audit trail without storing secrets ([ADR-0013](../../../architecture/decisions/0013-api-key-lifecycle-scope-and-expiry.md) decision 9). | Auditing successful writes only, or mixing failed bearer authentication (no workspace) into `AuditEvent`. |
| **Revoked keys are retained for v1** | Keeps audit/history visible; no retention policy exists yet ([ADR-0013](../../../architecture/decisions/0013-api-key-lifecycle-scope-and-expiry.md) decision 7). | Pruning or hiding revoked keys in v1. |

## Cross-Links

- [ADR-0007: Direct `key_hash` Lookup & Sandbox Keys](../../../architecture/decisions/0007-api-key-lookup-and-sandbox-keys.md)
- [ADR-0010: Lakio Naming & Key Prefixes](../../../architecture/decisions/0010-lakio-naming-and-key-prefixes.md)
- [ADR-0011: Suspended Recovery & Archiving](../../../architecture/decisions/0011-suspended-workspace-recovery-and-archiving.md)
- [ADR-0013: API Key Lifecycle, Scope, Expiry & Audit Semantics](../../../architecture/decisions/0013-api-key-lifecycle-scope-and-expiry.md)
- [Authentication Design](../../../architecture/backend/authentication.md)
- [Authorization & Tenancy](../../../architecture/backend/authorization-and-tenancy.md)
- [JSON Request / Response Scenarios](request-response.md)
- [Browser Verification Checklist](browser-verification.md)
