- **Status:** accepted
- **Last reviewed:** 2026-11-29
- **Owner:** unassigned

# ADR-0010: Lakio Brand Naming & `lk_live_` / `lk_test_` API Key Prefixes

- **Status:** Accepted (updates key prefixes in [ADR-0007](0007-api-key-lookup-and-sandbox-keys.md) and [ADR-0008](0008-workspace-ownership-and-lifecycle.md))
- **Date:** 2026-11-29

## Context

Earlier planning documents used the temporary working name `EmailGo` and derived the API key prefixes `eg_live_` and `eg_test_`. After brand evaluation, the platform name is finalized as **Lakio** (from Amharic *Laki*, "sender", + `-o`), positioning the product as developer-first email infrastructure (*"Email delivery, made simple."*).

## Decision

Standardize project naming and API token prefixes across all code, packages, and documentation:

| Surface | Standard Name |
| :--- | :--- |
| Brand | **Lakio** |
| Product Description | Email infrastructure (*"Email delivery, made simple."*) |
| Repository & Python SDK Package | `lakio` |
| Django Project Config Package | `config` |
| Django Domain Apps (P0) | `accounts`, `mail`, `billing` |
| Live API Key Prefix (`environment = LIVE`) | `lk_live_<32 hex>` (40 chars total; display `prefix` = first 16 chars) |
| Sandbox API Key Prefix (`environment = TEST`) | `lk_test_<32 hex>` (40 chars total; display `prefix` = first 16 chars) |

## Consequences

- **Positive:** Aligns token prefixes (`lk_live_` / `lk_test_`), repository naming, and future SDK packages with the final **Lakio** brand before any code or migrations are created.
- **Negative:** None prior to Slice 1 implementation.

## Links to Affected Docs

- [ADR-0007](0007-api-key-lookup-and-sandbox-keys.md)
- [ADR-0008](0008-workspace-ownership-and-lifecycle.md)
- [`../../../README.md`](../../../README.md)
- [`../backend/authentication.md`](../backend/authentication.md)
- [`../backend/database-design.md`](../backend/database-design.md)
