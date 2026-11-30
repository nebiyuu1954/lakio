- **Status:** accepted
- **Last reviewed:** 2026-11-30
- **Owner:** unassigned

# `accounts` Schema & Multi-Tenancy Foundation (Slice 1A)

This slice implements the six PostgreSQL tables and database-level invariants backing authentication, workspaces, role-based access control (RBAC), team invitations, scoped API keys, and immutable audit logs inside [apps/accounts/models/](../../../backend/apps/accounts/models/__init__.py).

## What Each Model Does

1. **`User` ([user.py](../../../backend/apps/accounts/models/user.py)):**
   - Custom `AUTH_USER_MODEL = "accounts.User"` using `UUIDField` PK and email login (`USERNAME_FIELD = "email"`).
   - `UserManager.normalize_email()` lowercases and trims the entire email address (`local@domain`); `clean()` and `save()` also normalize so direct `.create()` or Django Admin writes cannot store mixed-case duplicates.
   - Enforces case-insensitive uniqueness in PostgreSQL via `UniqueConstraint(Lower("email"), name="uniq_user_email_ci")`.
2. **`Workspace` ([workspace.py](../../../backend/apps/accounts/models/workspace.py)):**
   - The single tenant boundary across Lakio (`ADR-0005`).
   - Five-state lifecycle (`Status`): `SANDBOX` (default) -> `PENDING_REVIEW` -> `ACTIVE` -> `SUSPENDED` (with nullable `SuspendedReason`) -> `ARCHIVED` (`ADR-0008`, `ADR-0011`).
   - Exposes `@property is_disabled` (`status in {SUSPENDED, ARCHIVED}`) and `@property is_writable` (`not is_disabled`), plus partial index `idx_workspace_suspended` (`WHERE status = 'SUSPENDED'`).
3. **`WorkspaceMembership` ([workspace.py](../../../backend/apps/accounts/models/workspace.py)):**
   - Inherits `WorkspaceScopedModel`. Single source of truth for user roles: `OWNER`, `ADMIN`, `DEVELOPER`, `ACCOUNTANT`, `VIEWER`.
   - PostgreSQL constraints enforce at most one role per `(user, workspace)` (`uniq_membership_user_workspace`) and **at most one `OWNER` per workspace** (`uniq_workspace_single_owner`), while allowing multiple `ADMIN`s.
4. **`WorkspaceInvitation` ([invitation.py](../../../backend/apps/accounts/models/invitation.py)):**
   - Inherits `WorkspaceScopedModel`. Invites teammates by lowercase-normalized `email` with roles `ADMIN`, `DEVELOPER`, `ACCOUNTANT`, or `VIEWER` (never `OWNER`) and single-use HMAC-SHA256 `token_hash`.
   - Partial unique constraint `uniq_open_invite_workspace_email_ci` prevents duplicate open invites (`accepted_at IS NULL AND revoked_at IS NULL`) for the same email in one workspace while preserving historical accepted/revoked invites.
5. **`ApiKey` ([api_key.py](../../../backend/apps/accounts/models/api_key.py)):**
   - Inherits `WorkspaceScopedModel`. Stores programmatic credentials split into `LIVE` (`lk_live_...`) and `TEST` (`lk_test_...` Sandbox Inbox).
   - Uses direct O(1) lookup via unique `key_hash`, non-unique 16-char display `prefix`, `pepper_version` for zero-downtime pepper rotation (`ADR-0007`), PostgreSQL `ArrayField` `scopes` with `GinIndex`, partial index `idx_apikey_revoked`, and `is_active()` helper.
6. **`AuditEvent` ([audit.py](../../../backend/apps/accounts/models/audit.py)):**
   - Inherits `WorkspaceScopedMixin` directly and declares `workspace = ForeignKey(..., on_delete=PROTECT)` so deleting a workspace cannot silently wipe compliance history, while `actor` uses `SET_NULL`. Indexed by `(workspace, -created_at)`.

## Key Decisions & Alternatives

| Decision | Why We Chose It | Rejected Alternative |
| :--- | :--- | :--- |
| **Custom `User` (`email` login, UUID PK)** | Clean email-first auth (`ADR-0002`), no fake `username` column, case-insensitive uniqueness in Postgres. | Default `auth.User` + `Profile` join, or Plunk's 168h stateless JWT + 1h Redis user cache. |
| **`WorkspaceMembership(role="OWNER")` + partial unique index** | Single source of truth enforced by PostgreSQL (`ADR-0008`). | Separate `Workspace.owner` FK (creates dual-source-of-truth sync bugs). |
| **5-state `Workspace.status`** | Separates pre-KYC `SANDBOX` (`lk_test_` allowed) from `SUSPENDED` (3 recovery actions allowed) and `ARCHIVED` (`ADR-0008`, `ADR-0011`). | Single boolean `is_disabled` (cannot separate pre-live setup from abuse suspension or allow solo `OWNER` account deletion). |
| **Hashed multi-key `ApiKey` (`key_hash` + `pepper_version`)** | Zero plaintext storage, scoped blast radius, zero-downtime rotation, and O(1) lookup without 32-bit `prefix` collisions (`ADR-0007`, `ADR-0010`). | Plunk's single plaintext `sk_*` on `Project` (leaked to `MEMBER`s), or `bcrypt`/`Argon2` per API request (too slow on hot send paths). |
| **Nullable string fields (`# noqa: DJ001`)** | Preserves `null` vs. `""` for `terms_version`, `suspended_reason`, and `billing_email` matching `database-design.md`. | Storing `""` everywhere (would emit `"suspended_reason": ""` in JSON). |
| **`AuditEvent.workspace` (`PROTECT`)** | Guarantees compliance audit logs cannot be dropped by `CASCADE` (`ADR-0005`, `ADR-0011`). | `CASCADE` on `AuditEvent.workspace`. |

## Cross-Links

- [Database Design (`accounts`)](../../architecture/backend/database-design.md)
- [ADR-0007](../../architecture/decisions/0007-api-key-lookup-and-sandbox-keys.md), [ADR-0008](../../architecture/decisions/0008-workspace-ownership-and-lifecycle.md), [ADR-0010](../../architecture/decisions/0010-lakio-naming-and-key-prefixes.md), [ADR-0011](../../architecture/decisions/0011-suspended-workspace-recovery-and-archiving.md)
- [Target JSON Request / Response Scenarios](request-response.md)
