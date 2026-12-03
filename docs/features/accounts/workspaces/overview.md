- **Status:** accepted
- **Last reviewed:** 2026-12-02
- **Owner:** unassigned

# Workspaces, Memberships & Ownership Lifecycle (`accounts/features/workspaces/`)

Implements Lakio's multi-tenant workspace isolation boundary, RBAC permission classes ([permissions.py](../../../../backend/apps/accounts/permissions.py)), cross-app DTO facade ([facade.py](../../../../backend/apps/accounts/facade.py)), workspace settings & review submission, member management & safe offboarding, atomic ownership transfer, workspace archiving, and the `DELETE /api/auth/me` ownership guard ([ADR-0005](../../../architecture/decisions/0005-tenancy-model.md), [ADR-0008](../../../architecture/decisions/0008-workspace-ownership-and-lifecycle.md), [ADR-0011](../../../architecture/decisions/0011-suspended-workspace-recovery-and-archiving.md)).

## What This Feature Does

1. **URL-Path Tenancy & Live RBAC (`permissions.py` + `facade.py`):**
   - `IsWorkspaceMember` resolves `workspace_id` from URL kwargs directly against PostgreSQL (`get_workspace_context()`), raising `404 NOT_FOUND` on non-membership or foreign UUIDs.
   - Blocks writes (`POST`/`PUT`/`PATCH`/`DELETE`) with `403 WORKSPACE_DISABLED` when `status` is `SUSPENDED` or `ARCHIVED`, unless the view sets `allow_when_suspended = True` while `status == SUSPENDED`.
   - `HasWorkspaceRole(*roles)` enforces `WorkspaceMembership.role` (`OWNER`, `ADMIN`, `DEVELOPER`, `ACCOUNTANT`, `VIEWER`).
2. **Workspace Creation, Anti-Evasion & Settings:**
   - `POST /api/workspaces` blocks users belonging to any `SUSPENDED` workspace (`403 SUSPENDED_WORKSPACE_EXISTS`), creates a `SANDBOX` workspace + `OWNER` membership + `workspace.created` audit event atomically.
   - `PATCH /api/workspaces/<id>` (`OWNER`/`ADMIN`) updates `name` / `billing_email`; `POST .../submit-review` moves `SANDBOX -> PENDING_REVIEW`.
3. **Member Management & Offboarding (`ADR-0011`):**
   - `GET .../members` lists memberships (`OWNER`/`ADMIN`); `PATCH .../members/<member_id>` updates non-`OWNER` roles.
   - `GET .../members/<member_id>/created-keys` reveals active keys created by that member (without secrets).
   - `DELETE .../members/<member_id>` (`allow_when_suspended = True`) removes a non-`OWNER` member, validates optional `revoke_key_ids` against `.for_workspace()` + `created_by == member.user`, revokes chosen keys atomically, and returns `200 OK {"removed_member_id", "revoked_key_ids"}`.
4. **Atomic Ownership Transfer & Soft-Close Archiving:**
   - `POST .../transfer-ownership` (`OWNER` only) locks both rows with `select_for_update().order_by("id")`, demotes outgoing `OWNER` to `ADMIN` first (to satisfy `uniq_workspace_single_owner`), promotes target to `OWNER`, and logs `workspace.ownership_transferred`.
   - `POST .../archive` (`OWNER` only) sets `status = ARCHIVED`, revokes all active `ApiKey`s and open `WorkspaceInvitation`s atomically, and preserves `AuditEvent` history (`PROTECT`).
5. **Account Deletion Guard (`DELETE /api/auth/me`):**
   - Verifies `current_password`, blocks (`409 OWNER_OF_ACTIVE_WORKSPACES`) if the caller holds `role="OWNER"` on any non-`ARCHIVED` workspace, and otherwise deletes the user + logs out while keeping `AuditEvent` rows (`actor = SET_NULL`).

## Decisions & Rejected Alternatives

| Decision | Why We Chose It | Rejected Alternative |
| :--- | :--- | :--- |
| **Live PostgreSQL `get_workspace_context()`** | Zero stale auth window after role change, removal, or suspension. | **Plunk's `60s` Redis cache + `X-Project-Id` header** (header/param mismatch bugs and 60s stale window). |
| **Non-member & cross-tenant ID -> `404`** | Prevents UUID enumeration (`OWASP API1 BOLA`). | **Returning `403`** (confirms foreign workspace/member/key existence). |
| **Explicit `revoke_key_ids` + `200 OK` receipt** | Preserves shared production keys unless admin opts to revoke departing member's keys, and returns exact receipt. | **Auto-revoking all created keys** (breaks prod integrations) or **`204 No Content`** (no key receipt). |
| **Demote `OWNER` first inside `select_for_update()`** | Prevents deadlock & `uniq_workspace_single_owner` violation during ownership swap. | **Separate `Workspace.owner` FK** (desynchronization risk). |
