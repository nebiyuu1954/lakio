- **Status:** superseded (by [ADR-0007](0007-api-key-lookup-and-sandbox-keys.md))
- **Last reviewed:** 2026-11-27
- **Owner:** unassigned

# ADR-0003: Hashed, Scoped Multi-Key Architecture (`eg_live_`)

- **Status:** Superseded by [ADR-0007](0007-api-key-lookup-and-sandbox-keys.md)
- **Date:** 2026-11-27

## Context

In our Plunk research snapshot ([`workflows/authentication.md`](../../research/plunk/workflows/authentication.md), [`authorization-and-tenancy.md`](../../research/plunk/workflows/authorization-and-tenancy.md)), each `Project` stores a single plaintext `public` (`pk_*`) and single plaintext `secret` (`sk_*`) key directly on the `Project` row. Because `GET /users/@me/projects` serializes the full project row, any low-privilege `MEMBER` can read `sk_*` and bypass admin guards, and rotating a key immediately breaks existing integrations without grace periods while cached Redis copies keep old keys alive for 60 seconds.

## Decision

Model developer API credentials in a dedicated `accounts.ApiKey` table supporting **multiple keys per `Workspace`** with cryptographic hashing and explicit scopes:

- **Prefix & generation:** Generate high-entropy tokens prefixed with `eg_live_` (`secrets` CSPRNG). Store a non-secret display prefix (`prefix`) for identification in logs and UI lists. *(Do not store plaintext secrets in PostgreSQL or Redis.)*
- **Fast peppered hashing:** Compute `key_hash = HMAC-SHA256(SERVER_PEPPER, raw_key)` for lookup. **Do not use `bcrypt`/`Argon2` for high-QPS API keys**, as slow KDFs add prohibitive per-request CPU latency on `/v1/*` endpoints while random high-entropy API keys are not vulnerable to offline dictionary attacks.
- **One-time reveal:** Show the full raw secret **only once at creation**; list endpoints return metadata (`id`, `name`, `prefix`, `scopes`, `last_used_at`, `expires_at`, `revoked_at`, `created_at`) and never return `key_hash` or the raw key.
- **Scopes:** Store explicit scopes (initially `full_access` and `sending_access`, extensible in schema without rigid hardcoded enums across unrelated modules).
- **Zero-downtime rotation & revocation:** Multiple active keys per workspace allow creating a replacement key, deploying it, and then setting `revoked_at` on the old key. Revoked (`revoked_at IS NOT NULL`) or expired (`expires_at <= now()`) keys are rejected immediately.

## Consequences

- **Positive:** Eliminates secret leakage in workspace list payloads, limits blast radius via `sending_access` vs `full_access`, allows per-integration keys and auditability (`last_used_at`), and enables zero-downtime key rotation.
- **Negative:** Users who lose an API key cannot retrieve it and must generate a new one; requires secure `SERVER_PEPPER` secret management and careful throttling of `last_used_at` DB updates under high QPS.
- **Neutral:** Redis caching (if ever introduced for keys) must either be avoided in favor of indexed `key_hash` DB lookups or invalidated deterministically before taking effect.

## Alternatives Considered

- **Single plaintext `pk_*`/`sk_*` pair on `Workspace` (Plunk model):** Rejected due to `MEMBER` secret leakage, lack of key-level revocation/audit, and forced downtime during rotation.
- **Slow password hashes (`bcrypt`/`Argon2`) per API key:** Rejected due to CPU cost on transactional send bursts.

## Links to Affected Docs

- [`../backend/authentication.md`](../backend/authentication.md)
- [`../backend/database-design.md`](../backend/database-design.md)
- [`../../research/plunk/workflows/authentication.md`](../../research/plunk/workflows/authentication.md)

## Decision Confirmed

Confirmed 2026-11-27. Lookup strategy A (prefix index + HMAC verify). Scopes as `ArrayField`. Manual rotation only, no auto grace window. Key format `eg_live_` + 32 hex (40 chars). Prefix = first 16 chars. `eg_test_` prefix reserved for future use.
