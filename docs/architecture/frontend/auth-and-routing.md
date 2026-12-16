- **Status:** accepted
- **Last reviewed:** 2026-12-11
- **Owner:** Nebiyu
- **Implementation:** partial

# Frontend: API, Login, and Routing

How the dashboard talks to Django, keeps users logged in, handles errors, and decides which screens each role sees. Folder layout and coding rules are in [`structure-and-conventions.md`](structure-and-conventions.md). The backend side: [`auth.md`](../../features/accounts/auth.md), [`tenancy.md`](../tenancy.md), [`conventions.md`](../backend/conventions.md).

## One origin

The browser only talks to one address (`localhost:3000` locally, the app domain in production):

- `/api/*` and `/admin/*` go to Django.
- Everything else is a dashboard screen.
- Locally, Vite runs on port 3000 and forwards `/api` to Django on port 8000. In production a reverse proxy does the same and serves the built app (set up in [M5](../../roadmap/m5-ops-and-abuse.md)).
- File uploads (attachments in M2, receipts in M4) go straight to object storage through short-lived signed links, without cookies.
- Feature flags come from build settings now and from `GET /api/config` once it ships in M3.

## Typed API client

1. Django publishes its OpenAPI schema at `/api/schema/`.
2. `npm run openapi:gen` turns it into TypeScript types (`src/core/api/schema.d.ts`).
3. Every call in a feature's `api.ts` is checked against those types: paths, parameters, bodies, and responses.

Regenerate the types whenever the backend API changes.

## Cookies and CSRF

Every request sends cookies. Before any change (`POST`, `PUT`, `PATCH`, `DELETE`) the client makes sure it has the CSRF token, fetching it once from `GET /api/auth/csrf` if needed, and sends it as `X-CSRFToken`. If a change fails with `403 CSRF_FAILED` (for example a stale tab after logging in elsewhere), it refreshes the token and retries **once**; no other error is retried.

## Errors

Every error is turned into one typed error object (status, code, message, details, request id). Screens react like this:

| Error | What the user sees |
| :--- | :--- |
| `400 VALIDATION_ERROR` | Messages under the matching form fields |
| `401` / not logged in | `me` returns "no user"; protected screens go to `/login?redirect=…`; the login form says "Invalid email or password." |
| `403 EMAIL_NOT_VERIFIED` | A notice with a **Resend verification email** button |
| `403 WORKSPACE_DISABLED` / `SUSPENDED_WORKSPACE_EXISTS` | Workspace data is reloaded so the status banner is current, plus an explanation |
| `404 NOT_FOUND` | A "not found" state (other workspaces' data always looks missing) |
| `409 OWNER_OF_ACTIVE_WORKSPACES` | The workspaces blocking account deletion, with links to transfer or archive each |
| `429 RATE_LIMIT_EXCEEDED` | Submit disabled with a countdown |
| `500` or network failure | A friendly message with a copyable request id |

## Data caching

- Every workspace query includes the workspace id in its cache key, so tabs and workspaces never mix data. Workspace queries wait until the id is known.
- Client errors (`4xx`) are not retried.
- Logging out or deleting the account clears the whole cache, so no private data stays in memory.
- Switching workspace just navigates; each workspace's cached data stays separate (Plunk cleared everything instead).

## Routes

| Path | Who | Purpose |
| :--- | :--- | :--- |
| `/` | Anyone | Landing page |
| `/login`, `/register` | Logged out | Log in (with the resend-verification prompt) / create an account |
| `/verify-email?token=…` | Anyone | Verifies automatically when the link is opened |
| `/reset-password` | Anyone | Request a reset link, or set a new password from the link |
| `/accept-invite?token=…` | Anyone | Keeps the token through login or register, then joins and opens the workspace |
| `/workspaces` | Logged in | Opens the last-used workspace (if still valid), the first one, or "create" if there are none |
| `/workspaces/new` | Logged in | Create a workspace |
| `/account` | Logged in | Change password, delete account |
| `/workspaces/$workspaceId` | Members | Overview (workspace layout with the sidebar) |
| `/workspaces/$workspaceId/logs?status=…&search=…&email=…` | `OWNER`, `ADMIN`, `DEVELOPER`, `VIEWER` | Emails and their timelines ([logs](../../features/mail/logs.md)); `?email=` opens one |
| `/workspaces/$workspaceId/suppressions?reason=…&search=…` | `OWNER`, `ADMIN`, `DEVELOPER` | Blocked addresses ([suppressions](../../features/mail/suppressions.md)) |
| `/workspaces/$workspaceId/settings?tab=…` | Members, per role | Tabs: General, Team & Invites, Domains ([domains](../../features/mail/domains.md)), Audit Trail, API Keys, Billing (M4) |

Planned with their milestones: `sandbox` and `webhooks` (M3). They appear in the sidebar as **Soon** until then.

## Guards

1. **Login guard:** asks `GET /api/auth/me`; while waiting shows a loader; if not logged in, sends the user to `/login?redirect=<where they were>` so email links resume after login.
2. **Workspace guard:** checks the id is a UUID and loads the workspace. A `404` shows a "Workspace not found" card with a link back. It remembers the last workspace in browser storage **only** to choose where `/workspaces` opens next; that value is never sent to the API.
3. **Workspace switcher:** the sidebar dropdown lists every workspace with a role badge and status dot and navigates by URL, so tabs on different workspaces stay independent.

## What each role sees

The backend's [role table](../tenancy.md#who-may-do-what) is the source of truth; the dashboard mirrors it with a capability map (`accounts/lib/rbac.ts`) so users are not shown buttons that would fail. UI-only rules:

- **Settings tabs:** General (rename, submit for review) for `OWNER`/`ADMIN`, with transfer and archive for `OWNER` only; Team & Invites and Audit Trail for `OWNER`/`ADMIN`; Domains for `DEVELOPER`/`ADMIN`/`OWNER`; API Keys for `DEVELOPER`/`ADMIN`/`OWNER`; Billing for `ACCOUNTANT`/`ADMIN`/`OWNER`.
- **Domains:** add and verify for `DEVELOPER`/`ADMIN`/`OWNER`; delete only for `ADMIN`/`OWNER`; nothing changes while `SUSPENDED` or `ARCHIVED`.
- **`ACCOUNTANT` never sees** logs, the Sandbox Inbox, recipients, or message content.
- **Landing screen per role (planned):** once mail ships, `VIEWER` and `DEVELOPER` should land on Logs or the Sandbox Inbox instead of the Overview. Today `DEVELOPER` opens Settings → API Keys and `VIEWER` sees the read-only shell.
- **Role changes apply on reload.** After changing a member's role, the admin's success message offers a **Copy link** to the Team page to send to that member.

## Workspace status banner

| Status | Banner and behavior |
| :--- | :--- |
| `SANDBOX` | "Sandbox mode": use `lk_test_` keys; live sending unlocks after approval. **Submit for review** button |
| `PENDING_REVIEW` | "Under review": setup and sandbox testing keep working |
| `ACTIVE` | No banner |
| `SUSPENDED` | Red alert with the reason. Changes are disabled except the recovery actions: revoke a key, remove a member, and (from M4) upload a receipt |
| `ARCHIVED` | "Archived and read-only". Every change is disabled; the API Keys list stays visible read-only |

**Removing a member:** the dialog first loads the keys that member created and shows checkboxes, so the admin chooses which to revoke in the same action. **Transfer ownership** and **Archive** are `OWNER`-only confirmation dialogs.

## Known gaps

- The API key gaps (copy-once dialog can be closed early, base-path link, unknown role strings) are listed in [`api-keys.md`](../../features/accounts/api-keys.md#known-gaps).
