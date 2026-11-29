- **Status:** planned
- **Last reviewed:** 2026-11-29
- **Owner:** unassigned

> **Placeholder (`[PLACEHOLDER]`):** No frontend architecture is decided beyond keeping an open choice between reusing Plunk's dashboard (`apps/web`) or building focused v1 screens.

# Frontend Architecture

## Open Questions

1. **Reuse Plunk's `apps/web` vs. focused v1 screens:** Should v1 adapt Plunk's Next.js dashboard (~32k lines) or build a minimal v1 UI (Auth/Workspace, Domains, API Keys & Logs, Sandbox Inbox & Test Send, Billing Wallet — with hosted marketing Templates added in P1 per [ADR-0009](../decisions/0009-p0-delivery-core-scope.md)) tailored to our DRF endpoints? *(Rationale: Adapting Plunk saves layout time but brings `X-Project-Id` header coupling and SWR assumptions that clash with `/workspaces/<uuid>/...` routes.)*
2. **Generated TypeScript client from OpenAPI:** If we build or adapt a frontend, which TypeScript generator consumes `drf-spectacular`'s OpenAPI output in CI? *(Rationale: Shared Zod schemas will no longer exist once the backend moves to Django/DRF.)*
3. **Hosting & same-site cookie proxy:** Will the frontend deploy on the same top-level site/reverse-proxy as Django so `SameSite=Lax` session cookies and CSRF tokens work out of the box per ADR-0002? *(Rationale: Cross-domain frontend deployment would invalidate the same-site assumption in ADR-0002.)*
4. **Multi-tab workspace state:** How should URL path routing (`/workspaces/<uuid>/...`) replace `localStorage.activeProjectId` so switching tabs never mixes active tenants? *(Rationale: Plunk's `localStorage` approach leaks active workspace state across open browser tabs.)*
5. **Role-aware UI gating:** How will the UI conditionally hide or disable billing (`Accountant`), sending/keys (`Developer`), and member management (`Admin`) controls based on `WorkspaceMembership.role`? *(Rationale: Even though backend permissions enforce security, hiding unauthorized controls prevents confusing 403 flows.)*

This document will be promoted to `draft` when: the v1 dashboard strategy (adapting Plunk's UI vs. building five focused screens) and hosting origin layout are decided.
