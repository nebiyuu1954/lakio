- **Status:** accepted
- **Last reviewed:** 2026-12-14
- **Owner:** Nebiyu

# Architecture Decision Records (ADRs)

This directory is the **single source of truth** for cross-cutting architectural decisions.

- **Immutability rule:** The decision body (`Context`, `Decision`, `Consequences`, `Decision Confirmed`) of an accepted ADR is immutable—never rewrite history. Only the top `Status` metadata and an append-only cross-reference banner pointing to a superseding or extending ADR may be added when a newer ADR changes or narrows a decision.
- **Requirement:** Any change affecting app boundaries, authentication, tenancy, persistence, queues, or public API conventions requires an ADR here before implementation.

## Decision Log

| ADR | Title | Status | Date |
| :--- | :--- | :--- | :--- |
| [0001](0001-modular-monolith.md) | Three-App Modular Monolith with Single PostgreSQL Schema | `accepted` *(updated by 0008, 0009)* | 2026-11-27 |
| [0002](0002-dashboard-auth-sessions.md) | Django Session Authentication for Dashboard Users | `accepted` | 2026-11-27 |
| [0003](0003-api-key-hashing.md) | Hashed, Scoped Multi-Key Architecture (`eg_live_`) | `superseded by 0007` | 2026-11-27 |
| [0004](0004-api-framework.md) | Django REST Framework for Public and Dashboard APIs | `accepted` | 2026-11-27 |
| [0005](0005-tenancy-model.md) | Workspace Tenant Boundary & Mandatory QuerySet Scoping | `accepted` *(extended by 0008)* | 2026-11-27 |
| [0006](0006-background-jobs.md) | Celery and Redis Background Job Architecture | `accepted` | 2026-11-27 |
| [0007](0007-api-key-lookup-and-sandbox-keys.md) | Direct `key_hash` Lookup, Versioned Pepper Rotation & `eg_test_` Sandbox Keys | `accepted` *(updated by 0010, extended by 0013)* | 2026-11-28 |
| [0008](0008-workspace-ownership-and-lifecycle.md) | Workspace Ownership Role (`OWNER`) & Workspace Lifecycle State Machine | `accepted` *(updated by 0010, extended by 0011)* | 2026-11-28 |
| [0009](0009-p0-delivery-core-scope.md) | Scope `mail` to P0 Delivery Core (Defer `marketing` & `workflows` Apps to P1/P2) | `accepted` | 2026-11-28 |
| [0010](0010-lakio-naming-and-key-prefixes.md) | Lakio Brand Naming & `lk_live_` / `lk_test_` API Key Prefixes | `accepted` | 2026-11-29 |
| [0011](0011-suspended-workspace-recovery-and-archiving.md) | Suspended Workspace Recovery Writes, Workspace Archiving (`ARCHIVED`), & Member-Removal Key Handling | `accepted` *(extended by 0013)* | 2026-11-29 |
| [0012](0012-frontend-stack-and-structure.md) | Frontend Stack, Same-Origin `/api` Proxy & Feature-Sliced Structure | `accepted` | 2026-12-02 |
| [0013](0013-api-key-lifecycle-scope-and-expiry.md) | API Key Lifecycle, Scope, Expiry & Audit Semantics | `accepted` *(docs gate narrowed by 0014, decision 3 replaced by 0017)* | 2026-12-04 |
| [0014](0014-documentation-structure.md) | Documentation Structure: One Fact, One Home | `accepted` | 2026-12-06 |
| [0015](0015-dashboard-mirrors-plunk-with-own-code.md) | The Logged-In Dashboard Mirrors Plunk, Written With Our Own Code | `accepted` | 2026-12-06 |
| [0016](0016-sending-domain-states.md) | Sending Domain States | `accepted` *(extended by 0018)* | 2026-12-06 |
| [0017](0017-one-access-level-per-api-key.md) | One Access Level per API Key | `accepted` | 2026-12-07 |
| [0018](0018-sending-domain-ownership-and-removal.md) | Sending Domain Ownership, Roles, Removal, and Pending Checks | `accepted` *(extended by 0019)* | 2026-12-08 |
| [0019](0019-sending-domain-limits.md) | Sending Domain Limits and Renewable Holds | `accepted` | 2026-12-09 |
| [0020](0020-idempotency-replays-the-original-response.md) | Idempotency Replays the Original Response | `accepted` | 2026-12-10 |
| [0021](0021-message-status-machine.md) | Message Status Machine | `accepted` | 2026-12-11 |
| [0022](0022-ses-feedback-through-signed-sns.md) | SES Feedback Through Signed SNS Messages | `accepted` | 2026-12-11 |
| [0023](0023-per-workspace-suppression-list.md) | Per-Workspace Suppression List | `accepted` | 2026-12-11 |
| [0024](0024-email-bodies-hidden-from-viewers.md) | Email Bodies Hidden from Viewers in the Dashboard Logs | `accepted` | 2026-12-11 |
| [0025](0025-maintenance-sweeps-and-retention.md) | Maintenance Sweeps and Data Retention | `accepted` | 2026-12-14 |
| [0026](0026-send-retries-and-shared-rate-limit.md) | Send Retries and One Shared Sending Speed Limit | `accepted` | 2026-12-14 |
| [0027](0027-attachments-in-private-object-storage.md) | Attachments in Private Object Storage | `accepted` | 2026-12-14 |
