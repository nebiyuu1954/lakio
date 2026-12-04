- **Status:** accepted
- **Last reviewed:** 2026-12-04
- **Owner:** Nebiyu
- **Implementation:** partial

# Frontend Architecture (`frontend/`)

Lakio's dashboard and public web app is a **React 19 + Vite + TypeScript + Tailwind CSS v4** single-page application (`frontend/`, managed with `npm`) built to move in lockstep with the Django modular monolith ([ADR-0012](../decisions/0012-frontend-stack-and-structure.md)).

## Architectural Pillars

1. **Same-Origin Cookie + CSRF Plane ([ADR-0002](../decisions/0002-dashboard-auth-sessions.md)):** Shares one registrable origin with Django (`/api/*` proxied to Django; browser routes owned by the SPA) so `HttpOnly`, `SameSite=Lax` sessions and `csrftoken` cookies work without CORS exposure.
2. **OpenAPI-Typed Client + TanStack Query ([ADR-0004](../decisions/0004-api-framework.md)):** Consumes `drf-spectacular`'s `/api/schema/` via `openapi-typescript` + `openapi-fetch` and scopes server-state caches per `Workspace` ID.
3. **URL-Path Multi-Tab Tenancy ([ADR-0005](../decisions/0005-tenancy-model.md)):** Uses TanStack Router (`/workspaces/$workspaceId/...`) so every browser tab holds independent tenant context—eliminating Plunk's `localStorage.activeProjectId` mount-race and cross-tab leaks.
4. **Public Custom Pages + Plunk-Parity Dashboard UI:** Public routes (`/`, `/login`, `/register`, `/verify-email`, `/reset-password`, `/accept-invite`) use custom Lakio UI, while logged-in workspace screens mirror Plunk's clean layout and Radix/shadcn ergonomics using semantic Tailwind CSS v4 theme variables for effortless brand re-coloring.
5. **Mirrored Modular Feature-Sliced Codebase ([`application-structure.md`](application-structure.md)):** Organizes `src/app/`, `src/core/`, and `src/modules/{accounts,mail,billing}/features/<feature>/` cleanly behind `<module>/index.ts` public boundaries.

## Frontend Spec Directory

| Document | Mirrors Backend Doc | Responsibility |
| :--- | :--- | :--- |
| [`application-structure.md`](application-structure.md) | [`backend/application-structure.md`](../backend/application-structure.md) | `app/`, `core/`, `modules/` folder layout, feature slice files, and ESLint boundary rules |
| [`api-client-and-auth.md`](api-client-and-auth.md) | [`backend/authentication.md`](../backend/authentication.md), [`backend/api/README.md`](../backend/api/README.md) | `/api` proxy, OpenAPI TS generation, CSRF bootstrap, `{code, message, details, request_id}` handling, TanStack Query |
| [`routing-and-tenancy.md`](routing-and-tenancy.md) | [`backend/authorization-and-tenancy.md`](../backend/authorization-and-tenancy.md) | TanStack Router route tree, `/workspaces/$workspaceId/` guards, 5-role RBAC UI matrix, `ADR-0008`/`0011` lifecycle UX |
| [`ui-and-conventions.md`](ui-and-conventions.md) | [`development/coding-standards.md`](../../development/coding-standards.md) | Tailwind v4 `@theme` tokens, `src/core/ui/` shadcn primitives, Plunk layout parity, RHF + Zod, Vitest conventions |

## P0 Screen Roadmap (Synced With Backend Feats)

Per [ADR-0009](../decisions/0009-p0-delivery-core-scope.md), P0 ships only Delivery Core + Accounts + Billing screens; P1 (`marketing`: templates, contacts, segments, campaigns) and P2 (`workflows`) are deferred until their backend apps exist.

| Phase | Frontend Module | Screens & Flows | Backend Alignment |
| :--- | :--- | :--- | :--- |
| **Phase 1 (Ready Now)** | `accounts` | Custom landing (`/`), Auth (`/login`, `/register`, `/verify-email`, `/reset-password`), Invitation accept (`/accept-invite`), Workspace list/create/switcher, Dashboard shell & lifecycle banners, Workspace Settings (`General`, `Team & Invites` + member-removal `created-keys` modal, `Transfer Ownership`, `Archive`), API Keys (`lk_live_` / `lk_test_` copy-once modal, expiry presets/custom/no-expiry, `Expired` badge, `OWNER`/`ADMIN` revoke), Audit Trail (`/audit-events`), Account Settings (`/account` + delete guard) | `accounts` Feats 1A–1C + API Keys (implemented) |
| **Phase 2 (Follows `mail`)** | `mail` | Sandbox Inbox (`lk_test_`), Test Send modal, Domains (`DKIM`/`SPF`/`DMARC`/`MAIL FROM` + `DEGRADED` badge), Delivery & API Logs (`@tanstack/react-table`), Suppressions (bounce override vs. protected `COMPLAINT`), Signed Webhooks | Backend Feat 3 (`mail`) |
| **Phase 3 (Follows `billing`)** | `billing` | ETB prepaid wallet balance, CBE/Telebirr receipt screenshot upload, TIN/VAT invoice metadata, Usage Ledger & charts (`recharts`) | Backend Feat 4 (`billing`) |
| **Deferred (`P1`/`P2`)** | `marketing` / `workflows` | Templates, Contacts, Segments, Campaigns (`P1`), Visual Workflows & Inbound (`P2`) | Post-v1 ([`PLAN.md`](../../../PLAN.md)) |

## Key Divergences From Plunk's `apps/web`

- **Vite + TanStack Router + TanStack Query** instead of Next.js Pages Router + SWR.
- **No `localStorage.activeProjectId` or `X-Project-Id` header**; workspace identity comes strictly from `/workspaces/$workspaceId/...`.
- **OpenAPI generated types** (`schema.d.ts` from `drf-spectacular`) instead of `@plunk/shared` Zod monorepo packages.
- **5-Role RBAC & 5-State Workspace Lifecycle** (`ACCOUNTANT` PII isolation, `VIEWER` read-only logs, `SANDBOX`/`PENDING_REVIEW`/`SUSPENDED` recovery actions/`ARCHIVED` read-only).
