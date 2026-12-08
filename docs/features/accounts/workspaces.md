- **Status:** accepted
- **Last reviewed:** 2026-12-08
- **Owner:** Nebiyu
- **Implementation:** implemented
- **Milestone:** M0

# Feature: Workspaces, Members & Ownership (`accounts`)

## What it does

A workspace is one customer's private space in Lakio: its team, keys, domains, messages, and money all belong to it. This feature creates workspaces, changes their settings and lifecycle state, manages members and their roles, moves ownership safely, and archives a workspace. It also provides the workspace check every other dashboard endpoint relies on.

## Who can use it

Logged-in users with a session and CSRF token, on routes under `/api/workspaces/`. Who may do what is in the [role table](../../architecture/tenancy.md#who-may-do-what); for this feature:

| Action | Roles |
| :--- | :--- |
| Create a workspace; list my workspaces | Any logged-in user |
| See workspace settings | Any member |
| Change settings; submit for review; list, re-role, or remove members | `OWNER`, `ADMIN` |
| Transfer ownership; archive | `OWNER` |

## Needs (dependencies)

| From | What it needs | Why |
| :--- | :--- | :--- |
| `auth` | A logged-in user | Every route needs a session |
| `audit` | Record each change in the same transaction | A change and its history are never separated |
| `api_keys` | Find and revoke keys | Member removal and archiving can revoke keys |
| `invitations` | Revoke open invites | Archiving cancels pending invites |

## Inputs

| Endpoint | Purpose |
| :--- | :--- |
| `GET` / `POST /api/workspaces` | List mine / create one (I become `OWNER`, state `SANDBOX`) |
| `GET` / `PATCH /api/workspaces/{id}` | Read / change `name` and `billing_email` |
| `POST .../submit-review` | Ask platform staff to approve going live |
| `GET .../members` | List members, each with email, role, and `last_login_at` (when they last signed in to the dashboard, or `null` if never) |
| `PATCH .../members/{member_id}` | Change a member's role (never to or from `OWNER`) |
| `GET .../members/{member_id}/created-keys` | Show active keys that member created (no secrets), before removing them |
| `DELETE .../members/{member_id}` | Remove a member, optionally revoking chosen keys they created |
| `POST .../transfer-ownership` | Make another member `OWNER`; I become `ADMIN` |
| `POST .../archive` | Close the workspace for good |

Example: `DELETE .../members/{member_id}`

    { "revoke_key_ids": ["77777777-8888-4999-8aaa-bbbbbbbbbbbb"] }

## Outputs

| Kind | What |
| :--- | :--- |
| HTTP response | Workspace with `status`, my `role`, `member_count`, `api_key_count`; member removal returns a receipt of what was removed and revoked; archive returns how many keys and invites were revoked |
| Data written | `Workspace`, `WorkspaceMembership`; key and invite revocations |
| Audit events | `workspace.created`, `workspace.updated`, `workspace.review_submitted`, `workspace.review_approved`, `workspace.review_rejected`, `workspace.ownership_transferred`, `workspace.archived`, `member.role_updated`, `member.removed` |
| For other features | The workspace check used by every workspace route, and simple read-only workspace facts through `accounts/facade.py` |

Example response (`201`, create):

    { "id": "b4c1…", "name": "AddisPay OTP", "status": "SANDBOX", "suspended_reason": null,
      "billing_email": "finance@fintech.et", "role": "OWNER", "member_count": 1, "api_key_count": 0 }

## Data it owns

**`Workspace`**

| Field | Meaning |
| :--- | :--- |
| `id` | UUID; appears in every dashboard URL |
| `name` | Up to 100 characters |
| `status` | `SANDBOX` (default), `PENDING_REVIEW`, `ACTIVE`, `SUSPENDED`, `ARCHIVED` |
| `suspended_reason` | Only when suspended: `PAYMENT_FAILED`, `EMAIL_REPUTATION`, `PHISHING_DETECTED`, `MANUAL` |
| `billing_email` | Optional address for invoices; not a login |
| `created_at`, `updated_at` | Timestamps |

**`WorkspaceMembership`**: one row per user per workspace.

| Field | Meaning |
| :--- | :--- |
| `user`, `workspace` | Who, where; one membership per pair (database rule) |
| `role` | `OWNER`, `ADMIN`, `DEVELOPER`, `ACCOUNTANT`, `VIEWER`; **at most one `OWNER` per workspace** (database rule), any number of `ADMIN`s |
| `created_by` | Who added them; kept empty if that user is deleted |

Deleting a workspace or a user deletes the memberships. In practice workspaces are archived, not deleted: their audit history blocks deletion.

## State changes

| From | To | Triggered by |
| :--- | :--- | :--- |
| — | `SANDBOX` | Create |
| `SANDBOX` | `PENDING_REVIEW` | `submit-review` |
| `PENDING_REVIEW` (or `SANDBOX`) | `ACTIVE` | Platform staff in Django Admin (M5 builds the proper go-live review); logged as `workspace.review_approved` by "Lakio team" |
| `PENDING_REVIEW` | `SANDBOX` | Platform staff in Django Admin, when the review is not approved; logged as `workspace.review_rejected` |
| `ACTIVE` | `SUSPENDED` | Platform staff now; automatic pause in M5 |
| `SUSPENDED` | `ACTIVE` | Platform staff |
| `SANDBOX`, `PENDING_REVIEW`, `ACTIVE` | `ARCHIVED` | `archive`: also revokes every active key and open invite |

**What each state allows:** reads always work. `SUSPENDED` and `ARCHIVED` refuse changes, except that while `SUSPENDED` a member can still be removed and a key revoked ([ADR-0011](../../architecture/decisions/0011-suspended-workspace-recovery-and-archiving.md)). Live sending needs `ACTIVE`; `lk_test_` sandbox sending does not.

**Ownership:** there is always exactly one `OWNER`. The owner cannot be re-roled or removed; ownership moves only by transfer, and an owner can delete their account only after transferring or archiving.

## Failure cases

| What goes wrong | What the caller sees | What the system does |
| :--- | :--- | :--- |
| Not a member, or a workspace or member id from elsewhere | `404 NOT_FOUND` | Reveals nothing |
| Role not allowed | `403 PERMISSION_DENIED` | Nothing |
| Change while `SUSPENDED` (not an allowed recovery) or `ARCHIVED` | `403 WORKSPACE_DISABLED` | Nothing |
| Creating a workspace while in a suspended one | `403 SUSPENDED_WORKSPACE_EXISTS` | Stops escaping a suspension by starting fresh |
| Changing or removing the `OWNER` | `409 OWNER_TRANSFER_REQUIRED` | Nothing |
| Changing my own role / removing myself | `403 SELF_ROLE_CHANGE_NOT_ALLOWED` / `SELF_REMOVAL_NOT_ALLOWED` | Nothing |
| Transfer to an invalid member | `400 OWNERSHIP_TRANSFER_INVALID` | Nothing |
| Submit review when not `SANDBOX`; archive when already archived | `409 INVALID_WORKSPACE_STATE` | Nothing |
| `revoke_key_ids` includes a key that is not an active key this member created here | `404 NOT_FOUND` | Nothing is removed or revoked |

## Security and tenancy

- The workspace comes only from the URL and is checked against the database on every request, with no cache, so a removed member or suspended workspace loses access immediately ([`tenancy.md`](../../architecture/tenancy.md)).
- Keys are not revoked automatically when a member leaves: the admin chooses, because a shared production key could break live integrations.
- Security checklist items: authorization, tenancy, lifecycle ([`../../development/security-guidelines.md`](../../development/security-guidelines.md)).

## How it works (concepts)

- **Tenancy, roles, state machine:** [concepts](../../development/concepts.md#foundations-m0).
- **Database transaction and row locking:** [concepts](../../development/concepts.md#sending-m1). Ownership transfer locks both membership rows and **demotes the old owner before promoting the new one**, so the "one owner" database rule is never broken, even for an instant.
- **Archiving:** one transaction sets `ARCHIVED` and revokes keys and invites, so an archived workspace can never keep a working key.

## Decisions and rejected alternatives

| Decision | Why | Rejected alternatives | Record |
| :--- | :--- | :--- | :--- |
| Ownership is a membership role with a database rule | One source of truth | A separate `owner` link that can disagree | [ADR-0008](../../architecture/decisions/0008-workspace-ownership-and-lifecycle.md) |
| Five workspace states | Separates "not live yet", "suspended", and "archived" | One `is_disabled` flag | ADR-0008 |
| Live database check, no cache | No stale access after removal or suspension | Plunk's 60-second cache and header-based project | [ADR-0005](../../architecture/decisions/0005-tenancy-model.md) |
| `404` for other workspaces | Prevents guessing ids | `403`, which confirms the id exists | ADR-0005 |
| Admin picks which keys to revoke; response lists them | Protects shared production keys; clear receipt | Auto-revoking all their keys; an empty response | [ADR-0011](../../architecture/decisions/0011-suspended-workspace-recovery-and-archiving.md) |
| Small recovery list while suspended | Customers can clean up to get reinstated | Blocking everything | ADR-0011 |

## Tests that prove it

- [x] Creating a workspace makes me `OWNER` in `SANDBOX` and writes an audit event
- [x] Creating is blocked while I belong to a suspended workspace
- [x] Other workspaces' data returns `404`, never `403`
- [x] Role rules for settings and review submission
- [x] Changing a member's role in the dashboard asks for confirmation first (old and new role, what the new role can do); Cancel changes nothing
- [x] The member list shows each member's last sign-in: "3 hours ago" within 24 hours, the date after that, "Never" if they have not signed in
- [x] Member removal works while `SUSPENDED` but not `ARCHIVED`; created-keys listing
- [x] Owner protection, ownership transfer, and archive revoking keys and invites
- [x] Database rules: one membership per user per workspace, one `OWNER`, several `ADMIN`s; `is_disabled` and writable flags

## Where the code is

- Backend endpoints, lifecycle, and membership rules: [`backend/apps/accounts/features/workspaces/`](../../../backend/apps/accounts/features/workspaces/)
- Backend model: [`backend/apps/accounts/models/workspace.py`](../../../backend/apps/accounts/models/workspace.py)
- Backend role checks: [`backend/apps/accounts/permissions.py`](../../../backend/apps/accounts/permissions.py)
- Backend tests: [`backend/apps/accounts/tests/test_workspaces.py`](../../../backend/apps/accounts/tests/test_workspaces.py)
- Dashboard overview, settings, create, and dialogs: [`frontend/src/modules/accounts/features/workspaces/`](../../../frontend/src/modules/accounts/features/workspaces/)
- Dashboard layout, sidebar, and status banner: [`frontend/src/modules/accounts/components/`](../../../frontend/src/modules/accounts/components/)
- Dashboard roles, lifecycle, and menu rules: [`frontend/src/modules/accounts/lib/rbac.ts`](../../../frontend/src/modules/accounts/lib/rbac.ts), [`frontend/src/modules/accounts/lib/lifecycle.ts`](../../../frontend/src/modules/accounts/lib/lifecycle.ts), [`frontend/src/modules/accounts/lib/navigation.ts`](../../../frontend/src/modules/accounts/lib/navigation.ts)
- Dashboard tests: [`frontend/src/modules/accounts/features/workspaces/__tests__/settingsTabs.test.tsx`](../../../frontend/src/modules/accounts/features/workspaces/__tests__/settingsTabs.test.tsx), [`frontend/src/modules/accounts/lib/__tests__/`](../../../frontend/src/modules/accounts/lib/__tests__/)

## Related

- Shared rules and the role table: [`../../architecture/tenancy.md`](../../architecture/tenancy.md)
- Account deletion guard: [`auth.md`](auth.md)
- Go-live review (M5): `features/accounts/go-live-review.md`
