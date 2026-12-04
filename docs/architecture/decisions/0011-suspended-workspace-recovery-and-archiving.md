- **Status:** accepted
- **Last reviewed:** 2026-12-04
- **Owner:** Nebiyu

> **Extended by [ADR-0013](0013-api-key-lifecycle-scope-and-expiry.md):** Archived workspaces keep a read-only API key list; all key writes remain blocked.

# ADR-0011: Suspended Workspace Recovery Writes, Workspace Archiving (`ARCHIVED`), & Member-Removal Key Handling

- **Status:** Accepted (extends [ADR-0008](0008-workspace-ownership-and-lifecycle.md))
- **Date:** 2026-11-29

## Context

[ADR-0008](0008-workspace-ownership-and-lifecycle.md) introduced the `Workspace.status` lifecycle (`SANDBOX`, `PENDING_REVIEW`, `ACTIVE`, `SUSPENDED`) and specified that `SUSPENDED` workspaces block all state-changing HTTP writes (`POST`/`PUT`/`PATCH`/`DELETE`) and background AWS SES sends. Three operational gaps remain:

1. **Suspended workspaces cannot remediate incidents or resolve billing holds:** If a workspace is suspended due to a leaked API key, a compromised team member, or `PAYMENT_FAILED`, blocking *all* writes prevents the `OWNER`/`ADMIN`/`ACCOUNTANT` from revoking the leaked key, removing the compromised member, or uploading a payment receipt. Worse, if platform staff subsequently reactivate the workspace, an unrevoked leaked key would immediately resume working.
2. **No `ARCHIVED` terminal/inactive state for `OWNER` account deletion:** [ADR-0008](0008-workspace-ownership-and-lifecycle.md) forbids deleting a `User` who holds an `OWNER` membership until ownership is transferred or the workspace is deleted, while `AuditEvent.workspace` (`on_delete=PROTECT`) blocks hard-deleting workspaces with audit history. Solo owners therefore need a tenant-facing `ARCHIVED` state so they can close a workspace and delete their user account without violating `PROTECT`.
3. **API key lifecycle when a member is removed:** Keys belong to the workspace rather than the creator, so silently auto-revoking all keys created by a departing developer could break production integrations, yet leaving them active without warning risks lingering access if the departing member copied a key.

## Decision

1. **Allowlist three remediation/billing writes while `Workspace.status == SUSPENDED`:**
   - Read-only `GET` requests remain allowed for authorized members.
   - General state-changing writes (`POST`/`PUT`/`PATCH`/`DELETE`) and all live AWS SES / Sandbox sends remain blocked (`403`) while `SUSPENDED`.
   - **Explicitly permitted while `SUSPENDED`** (subject to normal role permissions and `AuditEvent` logging):
     1. **Revoke an API key** (`OWNER`, `ADMIN`, or `DEVELOPER` for `sending_access` keys).
     2. **Remove a team member** (`OWNER` or `ADMIN`, excluding `OWNER` itself).
     3. **Upload a payment receipt** (`OWNER`, `ADMIN`, or `ACCOUNTANT`).

2. **Add `ARCHIVED` as the fifth `Workspace.status` state:**
   - Allowed transitions: `SANDBOX` / `PENDING_REVIEW` / `ACTIVE` / `SUSPENDED` -> `ARCHIVED` triggered by the workspace `OWNER` (or platform staff).
   - Archiving a workspace runs inside `transaction.atomic()`, revokes all active `ApiKey` rows and open `WorkspaceInvitation` rows, sets `status = ARCHIVED`, and emits an `AuditEvent`.
   - `Workspace.is_disabled` returns `True` when `status in {SUSPENDED, ARCHIVED}`.
   - Once `ARCHIVED`, **all** tenant writes (including the three `SUSPENDED` recovery actions) and all sends are blocked (`403`); only platform staff may restore an `ARCHIVED` workspace or execute a retention purge after exporting/pruning expired `AuditEvent` rows.
   - `delete_user()` permits deleting a `User` whose `OWNER` memberships belong exclusively to `ARCHIVED` workspaces (deleting their `WorkspaceMembership` via `CASCADE` while preserving `AuditEvent` history under `PROTECT`).

3. **Explicit key-revocation prompt on member removal:**
   - Removing a workspace member does **not** automatically revoke workspace `ApiKey` rows they created.
   - Instead, the member-removal flow queries active keys where `created_by == target_user` and surfaces them to the acting `OWNER`/`ADMIN` with an explicit option to revoke selected (or all) keys in the same action.

## Consequences

- **Positive:** Owners/Admins can contain leaked keys and upload overdue payment receipts during suspension before staff reactivation; solo owners can archive workspaces and delete their accounts cleanly without breaking `AuditEvent` `PROTECT`; teams avoid surprise production outages on member offboarding while still getting clear visibility into creator-linked keys.
- **Negative:** `IsWorkspaceMember` must support a small per-view recovery allowlist flag when `status == SUSPENDED`, and `Workspace.status` gains one additional enum value (`ARCHIVED`).

## Alternatives Considered

- **Keep `SUSPENDED` 100% write-blocked:** Rejected because owners could neither revoke compromised keys before reactivation nor upload receipts to clear `PAYMENT_FAILED`.
- **Auto-revoke all keys on member removal:** Rejected because production `lk_live_` keys are often created by a lead developer and belong to the workspace, not the individual.

## Links to Affected Docs

- [ADR-0008](0008-workspace-ownership-and-lifecycle.md)
- [`../backend/database-design.md`](../backend/database-design.md)
- [`../backend/authorization-and-tenancy.md`](../backend/authorization-and-tenancy.md)
- [`../../product/domain-glossary.md`](../../product/domain-glossary.md)
