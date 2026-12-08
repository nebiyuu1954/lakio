- **Status:** accepted
- **Last reviewed:** 2026-12-07
- **Owner:** Nebiyu

# ADR-0017: One Access Level per API Key

- **Status:** Accepted (replaces decision 3 of [ADR-0013](0013-api-key-lifecycle-scope-and-expiry.md))
- **Date:** 2026-12-07

## Context

[ADR-0013](0013-api-key-lifecycle-scope-and-expiry.md) decision 3 let a key carry `sending_access`, `full_access`, or both, and the dashboard showed two tick boxes. Because `full_access` already includes sending, ticking both adds nothing, and tick boxes suggest a mix-and-match choice that does not exist. The owner found this confusing while testing M1 sending.

Plunk has no access levels: each project has one public key and one secret key (`plunk/packages/db/prisma/schema.prisma:46-47`; checked in `plunk/apps/api/src/middleware/auth.ts:114` and `:183`). Resend and SendGrid ask the user to pick one level per key (from memory, not checked against their current dashboards).

## Decision

- A key has exactly one access level: `sending_access` (send email only) or `full_access` (send plus manage domains and webhooks).
- The create endpoint keeps its `scopes` list, so the API shape and generated types do not change, but the list must hold exactly one level after duplicates collapse. Sending both, or none, is `400 VALIDATION_ERROR`. A list keeps room for finer-grained scopes later without breaking callers.
- The dashboard shows one choice, "Sending only" or "Full access", instead of tick boxes. `DEVELOPER` still cannot pick Full access (ADR-0013 decision 5).
- Keys created before this decision with both levels keep working and are treated as `full_access`; the dashboard labels them "Full access". No data is changed.
- Authorization is unchanged: `full_access` is enough for sending.

## Consequences

- **Positive:** the choice matches how access actually works, the screen is simpler, and the stored levels are honest.
- **Negative:** a caller that sent both levels now gets a `400`; only the dashboard creates keys today, so nobody outside is affected.
- **Security:** no change to what any key may do; the role rule for `full_access` stays.

## Alternatives Considered

- **Keep tick boxes but lock Sending when Full is ticked:** rejected; still looks like mix-and-match.
- **Replace `scopes` with a single `scope` field:** rejected; it breaks the API shape for no gain and closes the door on finer scopes.
- **Rewrite existing keys that carry both levels:** rejected; they already behave as `full_access`, and changing stored keys is needless risk.

## Links to Affected Docs

- [ADR-0013](0013-api-key-lifecycle-scope-and-expiry.md)
- [`../../features/accounts/api-keys.md`](../../features/accounts/api-keys.md)
