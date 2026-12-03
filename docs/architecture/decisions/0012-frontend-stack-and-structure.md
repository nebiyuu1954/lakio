- **Status:** accepted
- **Last reviewed:** 2026-12-02
- **Owner:** unassigned

# ADR-0012: Frontend Stack, Same-Origin `/api` Proxy & Feature-Sliced Structure

- **Status:** Accepted
- **Date:** 2026-12-02

## Context

[ADR-0002](0002-dashboard-auth-sessions.md), [ADR-0004](0004-api-framework.md), [ADR-0005](0005-tenancy-model.md), and [ADR-0009](0009-p0-delivery-core-scope.md) established the backend boundaries (Django sessions + CSRF on the same registrable origin, DRF + `drf-spectacular` OpenAPI schemas, `/workspaces/<uuid>/...` URL tenancy, and P0 Delivery Core scope), while [`../frontend/README.md`](../frontend/README.md) remained an unresolved placeholder.

In our Plunk research snapshot ([`../../research/plunk/frontend-architecture.md`](../../research/plunk/frontend-architecture.md)), Plunk splits its frontend across Next.js apps (`apps/landing`, `apps/web`), shares TypeScript/Zod types from `@plunk/shared`, fetches with SWR, and stores `activeProjectId` in `localStorage` sent via an `X-Project-Id` header—causing a documented mount-race and cross-tab tenant mixups. Because Lakio's backend is Python/Django (already exposing `drf-spectacular` schemas and `accounts` endpoints), we need a frontend architecture that:

1. Moves cleanly in lockstep with the P0 Django modular monolith without Next.js SSR overhead.
2. Preserves Plunk's clean logged-in dashboard ergonomics and component system while allowing custom Lakio public pages and easy future color re-theming.
3. Enforces URL-path workspace tenancy ([ADR-0005](0005-tenancy-model.md)) and same-origin `SameSite=Lax` + CSRF ([ADR-0002](0002-dashboard-auth-sessions.md)).

## Decision

1. **React 19 + Vite + TypeScript SPA (`npm`), single app for P0:**
   - Build `frontend/` as a single Vite SPA serving **custom public routes** (`/`, `/login`, `/register`, `/verify-email`, `/reset-password`, `/accept-invite`) alongside the **lazy-loaded (`React.lazy`) logged-in dashboard** (`/workspaces/$workspaceId/...`).
   - Replicate Plunk's logged-in layout and UX density for P0 screens (`accounts`, `mail`, `billing`), while deferring P1 (`marketing`) and P2 (`workflows`) UI modules per [ADR-0009](0009-p0-delivery-core-scope.md). *(A dedicated public marketing/landing site can be split out later only if SEO requirements demand it.)*

2. **Tailwind CSS v4 + CSS Variables + Owned shadcn/ui (`src/core/ui/`):**
   - Use **Tailwind CSS v4** with `@theme` semantic CSS variables (`--background`, `--foreground`, `--primary`, `--border`, etc.) so brand color updates require editing theme tokens rather than hunting hardcoded classes.
   - Own **shadcn/ui** (Radix UI + `class-variance-authority` + `lucide-react` + `sonner` + `cmdk`) primitives directly inside `frontend/src/core/ui/`, adding `@tanstack/react-table` and `recharts` when delivery logs and usage analytics ship.

3. **TanStack Router (Virtual File Routes) + URL-Path Workspace Tenancy (`/workspaces/$workspaceId/...`):**
   - Use **TanStack Router** with **`@tanstack/virtual-file-routes`** (`src/app/routes.ts` manifest + Vite `autoCodeSplitting: true`) for compile-time type-safe route params (`$workspaceId`) and typed URL search params (`?page=1&action=...`) without cryptic underscore/dot filesystem conventions—mirroring Django's `config/urls.py`.
   - Never use `localStorage` or `X-Project-Id` headers for API authorization or data fetching. Optional `localStorage` (`lakio_last_workspace_id`) may only be read as a convenience redirect target when visiting `/workspaces` after login.

4. **OpenAPI TypeScript Codegen + `openapi-fetch` + TanStack Query (v5):**
   - Generate `src/core/api/schema.d.ts` directly from Django's `GET /api/schema/` (`drf-spectacular`) via `openapi-typescript`—replacing Plunk's `@plunk/shared` monorepo coupling.
   - Wrap `openapi-fetch` in `src/core/api/client.ts` to enforce `credentials: "include"`, automatic `X-CSRFToken` injection from the `csrftoken` cookie (`GET /api/auth/csrf` bootstrap), and canonical `{code, message, details, request_id}` error normalization.
   - Use **TanStack Query (v5)** with workspace-scoped query keys (`["workspace", workspaceId, ...]`), `enabled: Boolean(workspaceId)` guards, and full `queryClient.clear()` on logout—replacing Plunk's global `mutate(() => true)` SWR invalidation.
   - Pair **React Hook Form + Zod** for client-side validation UX and field-level error mapping from DRF `details`.

5. **Same-Origin `/api` Prefix & Vite Dev Proxy (`port: 3000`):**
   - Mount Django's dashboard endpoints under `/api/` (e.g., `/api/auth/*`, `/api/workspaces/*`, `/api/invitations/*`) so reverse proxies (Nginx/Caddy in production, Vite on `http://localhost:3000` matching `FRONTEND_URL` in local dev) route `/api/*` unambiguously to Django while serving the React SPA on all browser routes (`/workspaces/...`, `/verify-email`, etc.) without URL collisions.

6. **Mirrored Modular Feature-Sliced Layout (`core/` + `modules/{public,accounts,mail,billing}/features/`):**
   - Mirror `backend/` ([`../backend/application-structure.md`](../backend/application-structure.md)) in `frontend/src/` with `app/` (`routes.ts`, `routeTree.gen.ts`, `layouts/`, `providers.tsx`), `core/` (technical primitives only), and `modules/{public,accounts,mail,billing}/features/<feature>/`, enforcing module boundaries via ESLint `no-restricted-imports` (only `<module>/index.ts` is public across sibling modules).

## Consequences

- **Positive:** TypeScript contracts stay 1:1 with DRF serializers via `/api/schema/`; multi-tab workspace isolation eliminates Plunk's `ActiveProjectProvider` mount race; same-origin `/api/*` routing avoids CORS complexity and keeps `SameSite=Lax` + CSRF intact; frontend modules evolve cleanly alongside backend vertical feats.
- **Negative:** Requires updating existing Django root dashboard routes in `backend/config/urls.py` to `/api/` (plus `docs/features/` examples) when frontend wiring starts, and adds a route-generation step for TanStack Router plus OpenAPI type regeneration when backend serializers change.

## Alternatives Considered

- **Porting Plunk's Next.js `apps/web` + SWR + `@plunk/ui`:** Rejected because Next.js SSR, SWR global cache invalidation, `X-Project-Id` header coupling, and `@plunk/shared` Prisma/Zod dependencies fight Django's session/URL-tenancy/OpenAPI architecture.
- **React Router + manual TypeScript interfaces:** Rejected in favor of TanStack Router's compile-time typed params/search filters and `openapi-typescript`'s automated DRF schema sync.
- **Separate `localhost:5173` CORS setup without `/api/` prefix:** Rejected because cross-origin credentials require `CORS_ALLOW_CREDENTIALS` and diverge from production same-origin cookie behavior ([ADR-0002](0002-dashboard-auth-sessions.md)).

## Links to Affected Docs

- [ADR-0002: Dashboard Session Authentication](0002-dashboard-auth-sessions.md)
- [ADR-0004: Django REST Framework & OpenAPI](0004-api-framework.md)
- [ADR-0005: Workspace Tenant Boundary](0005-tenancy-model.md)
- [ADR-0009: P0 Delivery Core Scope](0009-p0-delivery-core-scope.md)
- [`../frontend/README.md`](../frontend/README.md)
- [`../frontend/application-structure.md`](../frontend/application-structure.md)
- [`../frontend/api-client-and-auth.md`](../frontend/api-client-and-auth.md)
- [`../frontend/routing-and-tenancy.md`](../frontend/routing-and-tenancy.md)
- [`../frontend/ui-and-conventions.md`](../frontend/ui-and-conventions.md)
