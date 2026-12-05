- **Status:** accepted
- **Last reviewed:** 2026-12-06
- **Owner:** Nebiyu

> **Updated by [ADR-0010](0010-lakio-naming-and-key-prefixes.md):** Token prefixes `eg_live_` / `eg_test_` are renamed to `lk_live_` / `lk_test_` for **Lakio**.
>
> **Extended by [ADR-0013](0013-api-key-lifecycle-scope-and-expiry.md):** API key expiry display, combinable scopes, revoke authority, denied-attempt auditing, and live-key creation timing.

# ADR-0007: Direct `key_hash` Lookup, Versioned Pepper Rotation & `eg_test_` Sandbox Keys

- **Status:** Accepted (supersedes [ADR-0003](0003-api-key-hashing.md) on lookup, prefix uniqueness, pepper rotation, and `eg_test_`)
- **Date:** 2026-11-28

## Context

[ADR-0003](0003-api-key-hashing.md) initially selected Strategy A (a `unique=True` 16-character `prefix` lookup followed by HMAC verification) and left `eg_test_` reserved for future use. Under `eg_live_` (8 chars) + 32 hex chars, a 16-character `prefix` contains only 8 random hex characters (32 bits of entropy), introducing avoidable birthday-collision risk when `prefix` is constrained `unique=True`. In addition, pre-live workspaces need a zero-cost, reputation-safe way to test API integration visually before DNS and KYC approval.

## Decision

Supersede the lookup, prefix, pepper-rotation, and environment rules of [ADR-0003](0003-api-key-hashing.md) while retaining its hashed multi-key model, scopes, and one-time reveal:

1. **Direct `key_hash` lookup:** Compute `HMAC-SHA256(pepper, raw_key)` and query `accounts.ApiKey` directly via `key_hash` (`unique=True`, `db_index=True`).
2. **Non-unique display `prefix`:** Keep `prefix` (first 16 characters of the 40-character token) indexed (`db_index=True`) but **non-unique** strictly for UI display and log identification.
3. **Versioned `SERVER_PEPPER` rotation:** Add `pepper_version = SmallIntegerField(default=1)` on `ApiKey`. Settings maintain a `SERVER_PEPPERS: dict[int, bytes]` mapping (`CURRENT_PEPPER_VERSION` + prior active versions). Authentication hashes incoming secrets against active pepper versions (preferring current first) so `SERVER_PEPPER` can rotate without invalidating existing keys simultaneously.
4. **Two key environments (`LIVE` and `TEST`):**
   - `eg_live_<32 hex>` (`environment = LIVE`): Production delivery keys; require `Workspace.status == ACTIVE` for external AWS SES dispatch.
   - `eg_test_<32 hex>` (`environment = TEST`): Sandbox Inbox keys; usable while a workspace is `SANDBOX`, `PENDING_REVIEW`, or `ACTIVE`, persisting rendered test messages (`is_sandbox=True`) for dashboard inspection without dispatching to AWS SES or consuming paid quota.

## Consequences

- **Positive:** Eliminates 32-bit prefix collision errors, keeps hot-path API key lookup O(1) via `key_hash`, supports clean secret-pepper rotation, and enables safe pre-live developer testing via `eg_test_`.
- **Negative:** Rotating `SERVER_PEPPER` requires temporarily checking active prior pepper versions during auth until legacy keys are rotated out.

## Alternatives Considered

- **Retaining unique 16-char prefix lookup:** Rejected due to 32-bit birthday-collision risk.
- **Unversioned single `SERVER_PEPPER`:** Rejected because rotating a leaked pepper would instantly break all active keys.

## Links to Affected Docs

- [ADR-0003 (Superseded)](0003-api-key-hashing.md)
- [`../../features/accounts/api-keys.md`](../../features/accounts/api-keys.md)
- [`../system-map.md`](../system-map.md#accounts-tables)
