- **Status:** accepted
- **Last reviewed:** 2026-12-04
- **Owner:** Nebiyu

# Documentation Index

This is the single master index for all documentation in this repository.

- **What Plunk does (external reference):** [`docs/research/plunk/`](research/plunk/README.md)
- **What we decided (source of truth):** [`docs/architecture/decisions/`](architecture/decisions/README.md)

## Status Legend

| Label | Meaning |
| :--- | :--- |
| `planned` | File exists as a placeholder; no design decisions inside |
| `draft` | Real content, under active revision |
| `proposed` | Design written, pending human sign-off |
| `accepted` | Decision made; changes require a new ADR or explicit revision |
| `stale` | Known out of date; must be reviewed before use |
| `snapshot` | Research capture of an external commit; not our design |

## Implementation Legend

Architecture documents carry an `Implementation` line so "design" is never mistaken for "shipped":

| Label | Meaning |
| :--- | :--- |
| `implemented` | Code exists and matches the document |
| `partial` | Some code exists; the rest is design or pending work |
| `design` | No implementation yet |

The inventory below tracks `Status`, `Owner`, and `Last reviewed`; the `Implementation` value lives in each architecture file's header. `backend/scripts/check_docs.py` enforces those headers and the inventory as the 8th backend gate. From the repository root, `python check.py` runs every backend gate plus `frontend/npm run check`.

## Task-to-Doc Routing Table (Start Here Per Session)

Load **only** the docs needed for your current feat:

| Task / App | Required Reading | Update / Promote When Done |
| :--- | :--- | :--- |
| **Always (every session)** | [`../PLAN.md`](../PLAN.md), [`../AGENTS.md`](../AGENTS.md), [`development/coding-standards.md`](development/coding-standards.md), [`development/security-guidelines.md`](development/security-guidelines.md), [`product/domain-glossary.md`](product/domain-glossary.md) | — |
| **P0 `accounts` (Auth, Workspaces, RBAC, API Keys)** | [`ADR-0001`](architecture/decisions/0001-modular-monolith.md), [`ADR-0002`](architecture/decisions/0002-dashboard-auth-sessions.md), [`ADR-0007`](architecture/decisions/0007-api-key-lookup-and-sandbox-keys.md), [`ADR-0004`](architecture/decisions/0004-api-framework.md), [`ADR-0005`](architecture/decisions/0005-tenancy-model.md), [`ADR-0008`](architecture/decisions/0008-workspace-ownership-and-lifecycle.md), [`ADR-0010`](architecture/decisions/0010-lakio-naming-and-key-prefixes.md), [`ADR-0011`](architecture/decisions/0011-suspended-workspace-recovery-and-archiving.md), [`ADR-0013`](architecture/decisions/0013-api-key-lifecycle-scope-and-expiry.md), [`backend/database-design.md`](architecture/backend/database-design.md), [`backend/authentication.md`](architecture/backend/authentication.md), [`backend/authorization-and-tenancy.md`](architecture/backend/authorization-and-tenancy.md), [`features/accounts/api_keys/overview.md`](features/accounts/api_keys/overview.md), [`features/accounts/api_keys/request-response.md`](features/accounts/api_keys/request-response.md), [`features/accounts/api_keys/browser-verification.md`](features/accounts/api_keys/browser-verification.md) | Keep ADR-0013 and the API Keys feature docs in sync; promote `api/README.md` and `services-and-domain-logic.md` when `/v1/*` ships |
| **Task 4 / P0 `mail` (Send Pipeline, SES, SNS, Domains)** | [`ADR-0009`](architecture/decisions/0009-p0-delivery-core-scope.md), [`research/plunk/backend-architecture.md`](research/plunk/backend-architecture.md), [`research/plunk/workflows/README.md`](research/plunk/workflows/README.md), [`backend/email-delivery.md`](architecture/backend/email-delivery.md) | Add Plunk email-pipeline snapshot under `research/plunk/workflows/`; promote `email-delivery.md` |
| **P0 `billing` (ETB Wallet, CBE/Telebirr Receipts, VAT, Quota)** | [`ADR-0001`](architecture/decisions/0001-modular-monolith.md), [`backend/application-structure.md`](architecture/backend/application-structure.md), [`backend/billing.md`](architecture/backend/billing.md) | Promote `billing.md` from `planned` -> `draft` |
| **Task 6 / Workers, SMTP & Ops** | [`ADR-0006`](architecture/decisions/0006-background-jobs.md), [`backend/workers/README.md`](architecture/backend/workers/README.md), [`backend/smtp/README.md`](architecture/backend/smtp/README.md), [`infrastructure/README.md`](architecture/infrastructure/README.md) | Review/accept `ADR-0006`; promote `workers/README.md`, `smtp/README.md`, `infrastructure/README.md` |
| **Frontend (React + Vite + Tailwind)** | [`ADR-0012`](architecture/decisions/0012-frontend-stack-and-structure.md), [`frontend/README.md`](architecture/frontend/README.md), [`frontend/application-structure.md`](architecture/frontend/application-structure.md), [`frontend/api-client-and-auth.md`](architecture/frontend/api-client-and-auth.md), [`frontend/routing-and-tenancy.md`](architecture/frontend/routing-and-tenancy.md), [`frontend/ui-and-conventions.md`](architecture/frontend/ui-and-conventions.md) | Regenerate `schema.d.ts` on backend API changes; update feature docs as screens ship |
| **Local Setup & Testing** | [`development/local-setup.md`](development/local-setup.md), [`development/testing.md`](development/testing.md) | Promote when Django + Vite skeletons and test harnesses are complete |

## Master File Inventory

| Document | Status | Owner | Last reviewed |
| :--- | :--- | :--- | :--- |
| [`../README.md`](../README.md) | `accepted` | Nebiyu | 2026-12-04 |
| [`../PLAN.md`](../PLAN.md) | `accepted` | Nebiyu | 2026-12-04 |
| [`../AGENTS.md`](../AGENTS.md) | `accepted` | Nebiyu | 2026-12-04 |
| [`../CONTRIBUTING.md`](../CONTRIBUTING.md) | `proposed` | Nebiyu | 2026-12-04 |
| [`README.md`](README.md) | `accepted` | Nebiyu | 2026-12-04 |
| [`product/domain-glossary.md`](product/domain-glossary.md) | `accepted` | Nebiyu | 2026-11-29 |
| [`research/plunk/README.md`](research/plunk/README.md) | `proposed` | unassigned | 2026-11-27 |
| [`research/plunk/repository-overview.md`](research/plunk/repository-overview.md) | `snapshot` | unassigned | 2026-11-27 |
| [`research/plunk/system-overview.md`](research/plunk/system-overview.md) | `snapshot` | unassigned | 2026-11-27 |
| [`research/plunk/frontend-architecture.md`](research/plunk/frontend-architecture.md) | `snapshot` | unassigned | 2026-11-27 |
| [`research/plunk/backend-architecture.md`](research/plunk/backend-architecture.md) | `snapshot` | unassigned | 2026-11-27 |
| [`research/plunk/infrastructure.md`](research/plunk/infrastructure.md) | `snapshot` | unassigned | 2026-11-27 |
| [`research/plunk/workflows/README.md`](research/plunk/workflows/README.md) | `proposed` | unassigned | 2026-11-27 |
| [`research/plunk/workflows/authentication.md`](research/plunk/workflows/authentication.md) | `snapshot` | unassigned | 2026-11-27 |
| [`research/plunk/workflows/authorization-and-tenancy.md`](research/plunk/workflows/authorization-and-tenancy.md) | `snapshot` | unassigned | 2026-11-27 |
| [`architecture/system-overview.md`](architecture/system-overview.md) | `accepted` | Nebiyu | 2026-12-04 |
| [`architecture/decisions/README.md`](architecture/decisions/README.md) | `accepted` | Nebiyu | 2026-12-04 |
| [`architecture/decisions/0001-modular-monolith.md`](architecture/decisions/0001-modular-monolith.md) | `accepted` | Nebiyu | 2026-11-28 |
| [`architecture/decisions/0002-dashboard-auth-sessions.md`](architecture/decisions/0002-dashboard-auth-sessions.md) | `accepted` | Nebiyu | 2026-11-27 |
| [`architecture/decisions/0003-api-key-hashing.md`](architecture/decisions/0003-api-key-hashing.md) | `superseded by 0007` | Nebiyu | 2026-11-27 |
| [`architecture/decisions/0004-api-framework.md`](architecture/decisions/0004-api-framework.md) | `accepted` | Nebiyu | 2026-11-27 |
| [`architecture/decisions/0005-tenancy-model.md`](architecture/decisions/0005-tenancy-model.md) | `accepted` | Nebiyu | 2026-11-27 |
| [`architecture/decisions/0006-background-jobs.md`](architecture/decisions/0006-background-jobs.md) | `proposed` | Nebiyu | 2026-11-27 |
| [`architecture/decisions/0007-api-key-lookup-and-sandbox-keys.md`](architecture/decisions/0007-api-key-lookup-and-sandbox-keys.md) | `accepted` *(extended by 0013)* | Nebiyu | 2026-12-04 |
| [`architecture/decisions/0008-workspace-ownership-and-lifecycle.md`](architecture/decisions/0008-workspace-ownership-and-lifecycle.md) | `accepted` | Nebiyu | 2026-11-28 |
| [`architecture/decisions/0009-p0-delivery-core-scope.md`](architecture/decisions/0009-p0-delivery-core-scope.md) | `accepted` | Nebiyu | 2026-11-28 |
| [`architecture/decisions/0010-lakio-naming-and-key-prefixes.md`](architecture/decisions/0010-lakio-naming-and-key-prefixes.md) | `accepted` | Nebiyu | 2026-11-29 |
| [`architecture/decisions/0011-suspended-workspace-recovery-and-archiving.md`](architecture/decisions/0011-suspended-workspace-recovery-and-archiving.md) | `accepted` *(extended by 0013)* | Nebiyu | 2026-12-04 |
| [`architecture/decisions/0012-frontend-stack-and-structure.md`](architecture/decisions/0012-frontend-stack-and-structure.md) | `accepted` | Nebiyu | 2026-12-02 |
| [`architecture/decisions/0013-api-key-lifecycle-scope-and-expiry.md`](architecture/decisions/0013-api-key-lifecycle-scope-and-expiry.md) | `accepted` | Nebiyu | 2026-12-04 |
| [`architecture/backend/application-structure.md`](architecture/backend/application-structure.md) | `accepted` | Nebiyu | 2026-12-04 |
| [`architecture/backend/api/README.md`](architecture/backend/api/README.md) | `draft` | Nebiyu | 2026-12-04 |
| [`architecture/backend/authentication.md`](architecture/backend/authentication.md) | `accepted` | Nebiyu | 2026-12-04 |
| [`architecture/backend/authorization-and-tenancy.md`](architecture/backend/authorization-and-tenancy.md) | `accepted` | Nebiyu | 2026-12-04 |
| [`architecture/backend/database-design.md`](architecture/backend/database-design.md) | `draft` | Nebiyu | 2026-12-04 |
| [`architecture/backend/services-and-domain-logic.md`](architecture/backend/services-and-domain-logic.md) | `draft` | Nebiyu | 2026-12-04 |
| [`architecture/backend/email-delivery.md`](architecture/backend/email-delivery.md) | `planned` | Nebiyu | 2026-12-04 |
| [`architecture/backend/billing.md`](architecture/backend/billing.md) | `planned` | Nebiyu | 2026-12-04 |
| [`architecture/backend/smtp/README.md`](architecture/backend/smtp/README.md) | `planned` | Nebiyu | 2026-12-04 |
| [`architecture/backend/workers/README.md`](architecture/backend/workers/README.md) | `planned` | Nebiyu | 2026-12-04 |
| [`architecture/frontend/README.md`](architecture/frontend/README.md) | `accepted` | Nebiyu | 2026-12-04 |
| [`architecture/frontend/application-structure.md`](architecture/frontend/application-structure.md) | `accepted` | Nebiyu | 2026-12-04 |
| [`architecture/frontend/api-client-and-auth.md`](architecture/frontend/api-client-and-auth.md) | `accepted` | Nebiyu | 2026-12-04 |
| [`architecture/frontend/routing-and-tenancy.md`](architecture/frontend/routing-and-tenancy.md) | `accepted` | Nebiyu | 2026-12-04 |
| [`architecture/frontend/ui-and-conventions.md`](architecture/frontend/ui-and-conventions.md) | `accepted` | Nebiyu | 2026-12-04 |
| [`architecture/infrastructure/README.md`](architecture/infrastructure/README.md) | `planned` | Nebiyu | 2026-12-04 |
| [`development/local-setup.md`](development/local-setup.md) | `draft` | Nebiyu | 2026-12-04 |
| [`development/testing.md`](development/testing.md) | `draft` | Nebiyu | 2026-12-04 |
| [`development/coding-standards.md`](development/coding-standards.md) | `accepted` | Nebiyu | 2026-11-28 |
| [`development/security-guidelines.md`](development/security-guidelines.md) | `accepted` | Nebiyu | 2026-12-04 |
| [`features/core/overview.md`](features/core/overview.md) | `accepted` | Nebiyu | 2026-11-30 |
| [`features/core/request-response.md`](features/core/request-response.md) | `accepted` | Nebiyu | 2026-11-30 |
| [`features/accounts/schema-and-tenancy/overview.md`](features/accounts/schema-and-tenancy/overview.md) | `accepted` | Nebiyu | 2026-11-30 |
| [`features/accounts/schema-and-tenancy/request-response.md`](features/accounts/schema-and-tenancy/request-response.md) | `draft` | Nebiyu | 2026-11-30 |
| [`features/accounts/auth/overview.md`](features/accounts/auth/overview.md) | `accepted` | Nebiyu | 2026-12-03 |
| [`features/accounts/auth/request-response.md`](features/accounts/auth/request-response.md) | `accepted` | Nebiyu | 2026-12-03 |
| [`features/accounts/workspaces/overview.md`](features/accounts/workspaces/overview.md) | `accepted` | Nebiyu | 2026-12-02 |
| [`features/accounts/workspaces/request-response.md`](features/accounts/workspaces/request-response.md) | `accepted` | Nebiyu | 2026-12-02 |
| [`features/accounts/invitations/overview.md`](features/accounts/invitations/overview.md) | `accepted` | Nebiyu | 2026-12-02 |
| [`features/accounts/invitations/request-response.md`](features/accounts/invitations/request-response.md) | `accepted` | Nebiyu | 2026-12-02 |
| [`features/accounts/audit/overview.md`](features/accounts/audit/overview.md) | `accepted` | Nebiyu | 2026-12-02 |
| [`features/accounts/audit/request-response.md`](features/accounts/audit/request-response.md) | `accepted` | Nebiyu | 2026-12-02 |
| [`features/accounts/api_keys/overview.md`](features/accounts/api_keys/overview.md) | `accepted` | Nebiyu | 2026-12-04 |
| [`features/accounts/api_keys/request-response.md`](features/accounts/api_keys/request-response.md) | `accepted` | Nebiyu | 2026-12-04 |
| [`features/accounts/api_keys/browser-verification.md`](features/accounts/api_keys/browser-verification.md) | `draft` | Nebiyu | 2026-12-04 |
