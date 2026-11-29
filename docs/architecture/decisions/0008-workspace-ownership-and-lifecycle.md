- **Status:** accepted
- **Last reviewed:** 2026-11-28
- **Owner:** unassigned

> **Updated by [ADR-0010](0010-lakio-naming-and-key-prefixes.md):** Token prefixes `eg_live_` / `eg_test_` are renamed to `lk_live_` / `lk_test_` for **Lakio**.
>
> **Extended by [ADR-0011](0011-suspended-workspace-recovery-and-archiving.md):** While `SUSPENDED`, API key revocation, member removal, and payment receipt upload remain permitted; adds `ARCHIVED` as a fifth `Workspace.status` state so `OWNER`s can archive workspaces and delete their accounts.

# ADR-0008: Workspace Ownership Role (`OWNER`) & Workspace Lifecycle State Machine

- **Status:** Accepted (extends [ADR-0005](0005-tenancy-model.md))
- **Date:** 2026-11-28

## Context

[ADR-0005](0005-tenancy-model.md) established `Workspace` as the tenant boundary and `workspace.is_disabled` for blocking writes on suspended tenants, but left two architectural rules unspecified:

1. **Workspace ownership:** Early drafts alternated between "exactly one `ADMIN`" (blocking multi-admin teams) and a separate `Workspace.owner` foreign key (introducing a dual-source-of-truth invariant between `Workspace` and `WorkspaceMembership`).
2. **Pre-live vs. active vs. suspended lifecycle:** New signups cannot safely send live AWS SES traffic before domain verification, billing/top-up, or abuse vetting, and suspended workspaces need an explicit reactivation path.

## Decision

1. **Single-source-of-truth `OWNER` role:**
   - Model workspace ownership as the fifth `WorkspaceMembership.role` choice: `OWNER` alongside `ADMIN`, `DEVELOPER`, `ACCOUNTANT`, and `VIEWER`.
   - Enforce **at most one `OWNER`** at the PostgreSQL level via partial unique constraint `UniqueConstraint(fields=["workspace"], condition=Q(role="OWNER"), name="uniq_workspace_single_owner")`.
   - Enforce **at least one `OWNER`** at the service layer: `create_workspace()` always creates the creator's `OWNER` membership inside `transaction.atomic()`, `update_role()` / `remove_member()` forbid demoting/removing `OWNER`, `delete_user()` blocks deleting any user holding an `OWNER` membership until ownership is transferred or the workspace is deleted, and `transfer_ownership()` demotes the old `OWNER` to `ADMIN` before promoting the target member inside `select_for_update()`. Multiple `ADMIN`s are permitted.

2. **Four-state `Workspace.status` lifecycle (backing `workspace.is_disabled`):**
   - Replace bare boolean persistence with `Workspace.status` (`SANDBOX`, `PENDING_REVIEW`, `ACTIVE`, `SUSPENDED`; default `SANDBOX`) and nullable `suspended_reason` (`PAYMENT_FAILED`, `EMAIL_REPUTATION`, `PHISHING_DETECTED`, `MANUAL`).
   - Expose `@property def is_disabled(self) -> bool: return self.status == self.Status.SUSPENDED` on `Workspace`.
   - Allowed transitions and access rules:

| From | To | Trigger / Actor | Allowed Operations |
| :--- | :--- | :--- | :--- |
| *(created)* | `SANDBOX` | User creates workspace | Dashboard setup, invitations, receipt upload, `eg_test_` Sandbox Inbox sends (`eg_live_` SES sends blocked with `403`) |
| `SANDBOX` | `PENDING_REVIEW` | Workspace `OWNER`/`ADMIN`/`ACCOUNTANT` submits onboarding info or top-up receipt | Same as `SANDBOX` while awaiting review |
| `SANDBOX` / `PENDING_REVIEW` | `ACTIVE` | Platform staff approves in Django Admin | Full dashboard writes, `eg_test_` Sandbox, and `eg_live_` AWS SES delivery |
| `SANDBOX` / `PENDING_REVIEW` / `ACTIVE` | `SUSPENDED` | Automatic bounce/complaint/phishing detector, billing hold, or platform staff manual action | Read-only dashboard (`GET`); **all state-changing writes (`POST`/`PUT`/`PATCH`/`DELETE`) and background SES sends blocked (`403`)** |
| `SUSPENDED` | `ACTIVE` or `PENDING_REVIEW` | **Platform staff only** in Django Admin after remediation (clears `suspended_reason`, emits `AuditEvent`) | Restores prior capabilities; tenant members cannot self-reactivate |

## Consequences

- **Positive:** Eliminates dual-source-of-truth ownership bugs, enforces single-owner at the database layer, blocks abusive/unvetted live SES traffic by default (`SANDBOX`), and gives ops an explicit audit-logged reactivation flow from `SUSPENDED`.
- **Negative:** Requires staff review workflow in Django Admin (acceptable for Addis Ababa beta vetting and `Rule 9` SES protection).

## Alternatives Considered

- **`Workspace.owner` FK + 4 roles:** Rejected because keeping `Workspace.owner_id` synced with `WorkspaceMembership(role="ADMIN")` creates dual-source-of-truth complexity.
- **Boolean `is_disabled` only:** Rejected because pre-live `SANDBOX`/`PENDING_REVIEW` workspaces must configure domains, upload receipts, and test with `eg_test_` without pretending they are live or suspended.

## Links to Affected Docs

- [ADR-0005](0005-tenancy-model.md)
- [`../backend/database-design.md`](../backend/database-design.md)
- [`../backend/authorization-and-tenancy.md`](../backend/authorization-and-tenancy.md)
