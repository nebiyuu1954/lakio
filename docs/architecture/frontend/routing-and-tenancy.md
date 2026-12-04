- **Status:** accepted
- **Last reviewed:** 2026-12-04
- **Owner:** Nebiyu
- **Implementation:** partial

# Frontend Routing, Multi-Tab Tenancy & RBAC UI Gating

This specification translates Lakio's multi-tenancy, 5-role RBAC matrix, and workspace lifecycle rules ([ADR-0005](../decisions/0005-tenancy-model.md), [ADR-0008](../decisions/0008-workspace-ownership-and-lifecycle.md), [ADR-0011](../decisions/0011-suspended-workspace-recovery-and-archiving.md), [`../backend/authorization-and-tenancy.md`](../backend/authorization-and-tenancy.md)) into TanStack Router routes and UI guards.

## 1. TanStack Router Route Tree (`src/app/routes.ts`)

Routes are declared centrally in `src/app/routes.ts` using `@tanstack/virtual-file-routes` (mirroring `backend/config/urls.py`) and point directly into `src/modules/<module>/features/<feature>/pages/*.tsx`. All dashboard tenant routes embed `$workspaceId` directly in the URL path. Public auth/email-link routes match the exact paths emitted by `FRONTEND_URL` in [`auth/services.py`](../../../backend/apps/accounts/features/auth/services.py#L109-L128) and [`invitations/services.py`](../../../backend/apps/accounts/features/invitations/services.py#L59-L62).

| Route Path | Surface / Guard | Purpose & Notes |
| :--- | :--- | :--- |
| `/` | Public (custom Lakio UI) | Custom Lakio landing / home page (authenticated users see quick "Go to Dashboard" CTA or redirect option) |
| `/login` | Public (guest-only redirect) | Email + password login (`POST /api/auth/login`), inline `EMAIL_NOT_VERIFIED` resend CTA |
| `/register` | Public (guest-only redirect) | Registration (`POST /api/auth/register`) + terms notice |
| `/verify-email` | Public (`?token=...`) | Auto-submits `POST /api/auth/verify-email` when `?token=` is present; also offers manual resend |
| `/reset-password` | Public (`?uid=...&token=...`) | Request reset link (`POST /api/auth/password-reset`) or confirm new password (`POST /api/auth/password-reset/confirm`) |
| `/accept-invite` | Auth-aware (`?token=...`) | If logged out, preserves `?token=` through `/login` or `/register`; when authenticated, executes `POST /api/invitations/accept` and navigates to `/workspaces/$workspaceId` |
| `/workspaces` | `AuthGuard` | Resolves `GET /api/workspaces`: redirects to `lakio_last_workspace_id` (if still valid) or `workspaces[0]`, or `/workspaces/new` if zero workspaces |
| `/workspaces/new` | `AuthGuard` | Create a new `SANDBOX` workspace (`POST /api/workspaces`, handles `403 SUSPENDED_WORKSPACE_EXISTS`) |
| `/account` | `AuthGuard` (no workspace needed) | Change password (`POST /api/auth/password/change`) and Delete Account (`DELETE /api/auth/me`, showing `409` active owned workspaces if blocked) |
| `/workspaces/$workspaceId` | `AuthGuard` + `WorkspaceGuard` + `DashboardLayout` (lazy-loaded) | Overview / QuickStart home (Plunk-parity layout; Role-gated for `ACCOUNTANT`/`ADMIN`/`OWNER`, or redirects `VIEWER`/`DEVELOPER` to Logs/Sandbox) |
| `/workspaces/$workspaceId/logs` | `WorkspaceGuard` *(Phase 2 `mail`)* | Delivery Logs & `ApiRequest` logs (`VIEWER`, `DEVELOPER`, `ADMIN`, `OWNER`) |
| `/workspaces/$workspaceId/sandbox` | `WorkspaceGuard` *(Phase 2 `mail`)* | Visual Sandbox Inbox for `lk_test_` sends (`VIEWER`, `DEVELOPER`, `ADMIN`, `OWNER`) |
| `/workspaces/$workspaceId/domains` | `WorkspaceGuard` *(Phase 2 `mail`)* | Custom Domains (`DKIM`/`SPF`/`DMARC`/`MAIL FROM` + `DEGRADED` status) (`DEVELOPER`, `ADMIN`, `OWNER`) |
| `/workspaces/$workspaceId/suppressions` | `WorkspaceGuard` *(Phase 2 `mail`)* | Per-tenant suppressions + bounce override vs. protected `COMPLAINT` (`DEVELOPER`, `ADMIN`, `OWNER`) |
| `/workspaces/$workspaceId/webhooks` | `WorkspaceGuard` *(Phase 2 `mail`)* | Signed outbound webhooks (`DEVELOPER`, `ADMIN`, `OWNER`) |
| `/workspaces/$workspaceId/settings` | `WorkspaceGuard` | Tabbed settings (`?tab=general\|team\|audit\|api-keys\|billing` via TanStack Router `validateSearch`): General / Lifecycle (`Owner`/`Admin`), Team & Invitations (`Admin`/`Owner`), Audit Trail (`Admin`/`Owner`), API Keys (`Developer`/`Admin`/`Owner`; revoke target `Admin`/`Owner`), Billing ETB Wallet & Receipts (`Accountant`/`Admin`/`Owner`) |

## 2. Guards & Multi-Tab Workspace Switching

1. **`AuthGuard`:** Calls `useCurrentUser()` (`GET /api/auth/me`). While pending, renders full-screen loader. If `null`/unauthenticated, redirects to `/login?redirect=<currentPathWithSearch>` (so email links like `/accept-invite?token=...` resume seamlessly after sign-in).
2. **`WorkspaceGuard` (`$workspaceId` layout route):**
   - Validates `$workspaceId` is a UUID and reads `GET /api/workspaces/$workspaceId` (plus cached `GET /api/workspaces` for the sidebar Workspace Switcher).
   - If the backend returns `404` (invalid UUID or non-member per cross-tenant isolation), renders a clean Workspace Not Found card with a link back to `/workspaces` rather than leaking workspace existence.
   - Writes `lakio_last_workspace_id` to `localStorage` **only** as a convenience bookmark for the next `/workspaces` index visit—never sent as an HTTP header and never read by API calls.
3. **Workspace Switcher (Plunk Sidebar Parity):** The sidebar dropdown displays all `workspaces` (`role` badge + status dot) and navigates to `/workspaces/${nextWorkspace.id}/...` via TanStack Router `<Link>` / `navigate()`. Open browser tabs on different workspaces remain completely independent.

## 3. Role-Aware UI Gating (`accounts/lib/rbac.ts`)

Backend DRF permissions are the security boundary; the frontend uses a declarative `can(role, capability)` map so users never hit confusing `403` dead ends in navigation or buttons:

| UI Surface / Action | `VIEWER` | `DEVELOPER` | `ACCOUNTANT` | `ADMIN` | `OWNER` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Sidebar: Overview & Aggregate Usage | — | — | ✅ | ✅ | ✅ |
| Sidebar: Delivery Logs, API Logs & Sandbox Inbox *(P0)* | ✅ | ✅ | — | ✅ | ✅ |
| Action: Test Send (`lk_test_`) / Domains / Suppressions / Webhooks *(P0)* | — | ✅ | — | ✅ | ✅ |
| Settings Tab: `API Keys` — List & create `sending_access` *(P0)* | — | ✅ | — | ✅ | ✅ |
| Settings Tab: `API Keys` — Create `full_access` *(P0)* | — | — | — | ✅ | ✅ |
| Settings Tab: `API Keys` — Revoke any key *(ADR-0013 target)* | — | — | — | ✅ | ✅ |
| Settings Tab: `API Keys` — Archived workspace read-only *(ADR-0013)* | — | ✅ | — | ✅ | ✅ |
| Settings Tab: `Billing` (ETB Wallet, CBE/Telebirr receipts, VAT) *(P0)* | — | — | ✅ | ✅ | ✅ |
| Settings Tab: `Team & Invitations` (invite, update role, remove member) | — | — | — | ✅ | ✅ |
| Settings Tab: `Audit Trail` (`/audit-events` paginated table) | — | — | — | ✅ | ✅ |
| Settings Tab: `General` — Rename workspace / submit for review | — | — | — | ✅ | ✅ |
| Settings Tab: `General` — Transfer ownership & Archive workspace | — | — | — | — | ✅ |

- **Strict PII boundary:** `ACCOUNTANT` never sees Delivery Logs, Sandbox Inbox, or recipient/message bodies in the UI (matching [`../backend/authorization-and-tenancy.md`](../backend/authorization-and-tenancy.md#L27)).
- **Default landing tab per role:** Once `mail` ships, `VIEWER` and `DEVELOPER` should land on Logs / Sandbox Inbox instead of an unauthorized Overview page. Until then, `DEVELOPER` can open Settings -> API Keys directly; `VIEWER` has no dedicated workspace screen and sees the read-only workspace shell. The automatic redirect is target behavior, not yet implemented.
- **Role-change propagation:** A member's role is only re-read on load (`GET /api/workspaces/$workspaceId`), so a changed role applies on their next reload. After a role update on the `Team & Invitations` tab, the acting admin's success toast therefore shows the Team page URL (`/workspaces/$workspaceId/settings?tab=team&page=1&page_size=25`) with a **Copy link** action, so they can send it to the member who then reloads to pick up the new role.

## 4. Workspace Lifecycle & Recovery UX ([ADR-0008](../decisions/0008-workspace-ownership-and-lifecycle.md), [ADR-0011](../decisions/0011-suspended-workspace-recovery-and-archiving.md))

The `WorkspaceStatusBanner` inside `DashboardLayout` reflects `workspace.status` clearly:

| Status | Banner & Interactive Behavior |
| :--- | :--- |
| **`SANDBOX`** | Info banner: *"Sandbox mode — use `lk_test_` keys for the Sandbox Inbox. Live AWS SES sends unlock after approval."* Shows **"Submit for Review"** action (`POST /api/workspaces/$id/submit-review`) for `OWNER`/`ADMIN`/`ACCOUNTANT`. |
| **`PENDING_REVIEW`** | Info banner: *"Under review — dashboard setup and `lk_test_` Sandbox testing remain enabled while platform staff verify your workspace."* |
| **`ACTIVE`** | No warning banner; full P0 features enabled according to member role. |
| **`SUSPENDED`** | Destructive alert showing `suspended_reason` (`PAYMENT_FAILED`, `EMAIL_REPUTATION`, `PHISHING_DETECTED`, `MANUAL`) + instructions. General write buttons are disabled with clear tooltips, **except the 3 `ADR-0011` recovery actions** remain enabled for authorized roles: **(1) Revoke API key**, **(2) Remove team member**, **(3) Upload payment receipt**. |
| **`ARCHIVED`** | Read-only banner: *"This workspace is archived and read-only. Platform staff must restore it."* Every mutating action (including the 3 recovery writes) is disabled. The API Keys tab remains visible read-only to roles with `api_keys:list`; `GET` still returns the key list, while `POST`/`DELETE` return `403 WORKSPACE_DISABLED` ([ADR-0013](../decisions/0013-api-key-lifecycle-scope-and-expiry.md) decision 1). |

### Offboarding & Ownership Flows (Built Into Phase 1 UI)

- **Member Removal Key Prompt ([ADR-0011](../decisions/0011-suspended-workspace-recovery-and-archiving.md#L35-L38)):** Clicking **Remove Member** fetches `GET /api/workspaces/$id/members/$memberId/created-keys`. If active keys created by that member exist, the confirmation dialog renders checkboxes so the `OWNER`/`ADMIN` can choose which `revoke_key_ids` to revoke in the same `DELETE` request—preventing accidental production outages while surfacing lingering access.
- **Transfer Ownership & Archive:** `OWNER`-only confirmation dialogs inside Workspace Settings (`POST .../transfer-ownership`, `POST .../archive`), keeping single-owner invariants clear in copy.
