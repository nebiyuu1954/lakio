- **Status:** accepted
- **Last reviewed:** 2026-11-28
- **Owner:** unassigned

> **Updated by [ADR-0008](0008-workspace-ownership-and-lifecycle.md) & [ADR-0009](0009-p0-delivery-core-scope.md):** `accounts` includes the `OWNER` role (`WorkspaceMembership`), and `mail` is scoped in P0 strictly to the Delivery Core with `marketing` and `workflows` deferred to P1/P2 apps.

# ADR-0001: Three-App Modular Monolith with Single PostgreSQL Schema

- **Status:** Accepted
- **Date:** 2026-11-27

## Context

From the project handover and Blueprint Revision 2, we are building a solo/small-team Django email platform targeting 30 h/week sustainable velocity. Over-fragmenting into seven Django apps, multiple database schemas, or microservices early adds cross-service auth complexity (such as JWKS), distributed transaction failures, and schema-router overhead without Phase 1 throughput need.

At the same time, keeping all business rules in an unstructured monolith creates Plunk-style service entanglement (where billing, authentication, sending, and abuse rules directly read and mutate each other's tables).

## Decision

Structure the backend as a **modular monolith of three Django apps inside a single PostgreSQL schema**:

1. **`accounts`**: Users, `Workspace`, `WorkspaceMembership`, roles (`Admin`, `Developer`, `Accountant`, `Viewer`), `ApiKey`, and `AuditEvent`.
2. **`mail`**: Sending domains, `Message`, `EmailEvent`, per-tenant suppressions, templates, contacts, segments, campaigns, and workflows.
3. **`billing`**: Prepaid ETB wallets, Chapa/CBE top-up transactions, usage ledger, invoices, and quota reserve/commit/release records.

Enforce modular boundaries cleanly in Python:
- Use **normal PostgreSQL foreign keys** across tables (`UUIDField` primary keys, no schema-per-app, no UUID-only pseudo-foreign keys).
- Enforce that **cross-app calls go through `<app>/facade.py`** returning frozen dataclasses or typed DTOs, checked automatically via `import-linter` so no app imports another app's `models.py` or internal services.
- Defer service extraction until real scale demands it (~5–10M emails/month), at which point only the high-throughput `mail` send pipeline—not `accounts`—would ever be considered for extraction.

## Consequences

- **Positive:** Native database transactions and foreign-key integrity across auth, mail sending, and quota accounting; single deployment unit; fast local testing; enforced domain separation via `import-linter`.
- **Negative:** Requires discipline to maintain `facade.py` interfaces and run `import-linter` in CI so shortcuts do not bypass module boundaries.
- **Neutral:** Cross-app domain state changes remain coupled to one PostgreSQL database instance, which suits single-region deployment until multi-million monthly send volumes.

## Alternatives Considered

- **Seven-app / multi-schema split (`django-tenants`):** Rejected due to migration pain, join restrictions, and premature operational complexity (Revision 2).
- **Separate .NET auth service with RS256/JWKS:** Rejected because `accounts` is low-QPS and distributed auth overhead slows P0 delivery.

## Links to Affected Docs

- [`../backend/application-structure.md`](../backend/application-structure.md)
- [`../backend/database-design.md`](../backend/database-design.md)
- [`../system-overview.md`](../system-overview.md)

## Decision Confirmed

Confirmed 2026-11-27. Three apps (`accounts`, `mail`, `billing`), single PostgreSQL schema, normal foreign keys.
