- **Status:** draft
- **Last reviewed:** 2026-12-04
- **Owner:** Nebiyu
- **Implementation:** partial

# Database Design (`accounts` App Baseline)

This document specifies the accounts app database schema for P0. The mail and billing schemas are explicitly out of scope here and will be designed when those apps enter active development. See [ADR-0001](../decisions/0001-modular-monolith.md), [ADR-0002](../decisions/0002-dashboard-auth-sessions.md), [ADR-0007](../decisions/0007-api-key-lookup-and-sandbox-keys.md), [ADR-0008](../decisions/0008-workspace-ownership-and-lifecycle.md), [ADR-0010](../decisions/0010-lakio-naming-and-key-prefixes.md), and [ADR-0011](../decisions/0011-suspended-workspace-recovery-and-archiving.md).

For canonical domain terminology (`Workspace` vs. Plunk `Project`, `Message` vs. `Email`), see [`../../product/domain-glossary.md`](../../product/domain-glossary.md).

## Entity Relationship Diagram (`accounts`)

```mermaid
erDiagram
    User ||--o{ WorkspaceMembership : "memberships"
    Workspace ||--o{ WorkspaceMembership : "members"
    Workspace ||--o{ WorkspaceInvitation : "invitations"
    Workspace ||--o{ ApiKey : "api_keys"
    Workspace ||--o{ AuditEvent : "audit_events (PROTECT)"
    User ||--o{ AuditEvent : "actor (SET_NULL)"
    User ||--o{ WorkspaceMembership : "created_by (SET_NULL)"
    User ||--o{ WorkspaceInvitation : "invited_by (SET_NULL)"
    User ||--o{ ApiKey : "created_by / revoked_by (SET_NULL)"

    User {
        uuid id PK
        string email UK
        datetime email_verified_at
        boolean is_active
        boolean is_staff
        boolean is_superuser
        string password
        datetime last_login
        datetime created_at
        datetime updated_at
        datetime terms_accepted_at
        string terms_version
    }

    Workspace {
        uuid id PK
        string name
        string status
        string suspended_reason
        string billing_email
        datetime created_at
        datetime updated_at
    }

    WorkspaceMembership {
        uuid id PK
        uuid user_id FK
        uuid workspace_id FK
        string role
        datetime created_at
        datetime updated_at
        uuid created_by_id FK
    }

    WorkspaceInvitation {
        uuid id PK
        uuid workspace_id FK
        string email
        string role
        string token_hash UK
        uuid invited_by_id FK
        datetime expires_at
        datetime accepted_at
        datetime revoked_at
        datetime created_at
    }

    ApiKey {
        uuid id PK
        uuid workspace_id FK
        string name
        string environment
        smallint pepper_version
        string prefix
        string key_hash UK
        array scopes
        uuid created_by_id FK
        datetime created_at
        datetime updated_at
        datetime last_used_at
        datetime expires_at
        datetime revoked_at
        uuid revoked_by_id FK
    }

    AuditEvent {
        uuid id PK
        uuid workspace_id FK
        uuid actor_id FK
        string action
        string target_type
        uuid target_id
        json metadata
        datetime created_at
    }
```

## Model Specifications

### `User`

Custom user model inheriting `AbstractBaseUser` + `PermissionsMixin` with `USERNAME_FIELD = "email"`, `REQUIRED_FIELDS = []`, and a custom `UserManager` (`create_user()`, `create_superuser()`) for Django Admin integration.

| Field | Type | Nullability | Default | Notes |
| :--- | :--- | :--- | :--- | :--- |
| `id` | `UUIDField` | Non-null | `uuid4` | Primary key |
| `email` | `EmailField` | Non-null | — | `unique=True` (required for Django's `USERNAME_FIELD` `auth.E003` check) **plus** `UniqueConstraint(Lower("email"), name="uniq_user_email_ci")`; normalized lowercase on save (`UserManager` / `clean()`) and on login lookup |
| `email_verified_at` | `DateTimeField` | Nullable | `None` | Timestamp when email was verified |
| `is_active` | `BooleanField` | Non-null | `True` | Django authentication active flag |
| `is_staff` | `BooleanField` | Non-null | `False` | Grants access to Django Admin ops console |
| `is_superuser` | `BooleanField` | Non-null | `False` | Inherited from `PermissionsMixin` |
| `password` | `CharField` | Non-null | — | Inherited from `AbstractBaseUser` |
| `last_login` | `DateTimeField` | Nullable | `None` | Inherited from `AbstractBaseUser` |
| `created_at` | `DateTimeField` | Non-null | `auto_now_add` | Creation timestamp |
| `updated_at` | `DateTimeField` | Non-null | `auto_now` | Last modification timestamp |
| `terms_accepted_at` | `DateTimeField` | Nullable | `None` | Timestamp of Terms acceptance |
| `terms_version` | `CharField(20)` | Nullable | `None` | Version identifier of accepted Terms |

### `Workspace`

| Field | Type | Nullability | Default | Notes |
| :--- | :--- | :--- | :--- | :--- |
| `id` | `UUIDField` | Non-null | `uuid4` | Primary key (tenant identifier in URLs and FKs) |
| `name` | `CharField(100)` | Non-null | — | Human-readable workspace name |
| `status` | `CharField(20)` | Non-null | `SANDBOX` | Choices: `SANDBOX`, `PENDING_REVIEW`, `ACTIVE`, `SUSPENDED`, `ARCHIVED` (`is_disabled` property returns `status in {SUSPENDED, ARCHIVED}`) |
| `suspended_reason` | `CharField(32)` | Nullable | `None` | Choices: `PAYMENT_FAILED`, `EMAIL_REPUTATION`, `PHISHING_DETECTED`, `MANUAL` |
| `billing_email` | `EmailField` | Nullable | `None` | Optional non-login recipient email for VAT invoices/receipts |
| `created_at` | `DateTimeField` | Non-null | `auto_now_add` | Creation timestamp |
| `updated_at` | `DateTimeField` | Non-null | `auto_now` | Last modification timestamp |

### `WorkspaceMembership`

| Field | Type | Nullability | Default | Notes |
| :--- | :--- | :--- | :--- | :--- |
| `id` | `UUIDField` | Non-null | `uuid4` | Primary key |
| `user` | `ForeignKey(User)` | Non-null | — | `on_delete=CASCADE` |
| `workspace` | `ForeignKey(Workspace)` | Non-null | — | `on_delete=CASCADE` |
| `role` | `CharField` | Non-null | — | Choices: `OWNER`, `ADMIN`, `DEVELOPER`, `ACCOUNTANT`, `VIEWER` |
| `created_at` | `DateTimeField` | Non-null | `auto_now_add` | Creation timestamp |
| `updated_at` | `DateTimeField` | Non-null | `auto_now` | Last modification timestamp |
| `created_by` | `ForeignKey(User)` | Nullable | `None` | `on_delete=SET_NULL`; user who granted membership |

### `WorkspaceInvitation`

| Field | Type | Nullability | Default | Notes |
| :--- | :--- | :--- | :--- | :--- |
| `id` | `UUIDField` | Non-null | `uuid4` | Primary key |
| `workspace` | `ForeignKey(Workspace)` | Non-null | — | `on_delete=CASCADE` |
| `email` | `EmailField` | Non-null | — | Invitee email (normalized lowercase) |
| `role` | `CharField` | Non-null | — | Choices: `ADMIN`, `DEVELOPER`, `ACCOUNTANT`, `VIEWER` (never `OWNER`) |
| `token_hash` | `CharField(64)` | Non-null | — | `unique=True`, `db_index=True`; `HMAC-SHA256(SERVER_PEPPER, raw_token)` digest of single-use invite token |
| `invited_by` | `ForeignKey(User)` | Nullable | `None` | `on_delete=SET_NULL` |
| `expires_at` | `DateTimeField` | Non-null | — | Invite expiration timestamp; `accept()` rejects `expires_at <= now()`, and expired open invites are excluded by query filter and pruned periodically |
| `accepted_at` | `DateTimeField` | Nullable | `None` | Set when invite is accepted |
| `revoked_at` | `DateTimeField` | Nullable | `None` | Set if an Admin/Owner cancels the pending invite |
| `created_at` | `DateTimeField` | Non-null | `auto_now_add` | Creation timestamp |

### `ApiKey`

| Field | Type | Nullability | Default | Notes |
| :--- | :--- | :--- | :--- | :--- |
| `id` | `UUIDField` | Non-null | `uuid4` | Primary key |
| `workspace` | `ForeignKey(Workspace)` | Non-null | — | `on_delete=CASCADE` |
| `name` | `CharField(100)` | Non-null | — | Caller-chosen label for key management |
| `environment` | `CharField(8)` | Non-null | `LIVE` | Choices: `LIVE` (`lk_live_`) or `TEST` (`lk_test_` Sandbox Inbox mode) |
| `pepper_version` | `PositiveSmallIntegerField` | Non-null | `1` | Tracks which `SERVER_PEPPERS[version]` computed `key_hash` for zero-downtime pepper rotation ([ADR-0007](../decisions/0007-api-key-lookup-and-sandbox-keys.md)) |
| `prefix` | `CharField(16)` | Non-null | — | `db_index=True` (non-unique display prefix: first 16 chars of `lk_live_` / `lk_test_` + 32 hex key; see [ADR-0007](../decisions/0007-api-key-lookup-and-sandbox-keys.md), [ADR-0010](../decisions/0010-lakio-naming-and-key-prefixes.md)) |
| `key_hash` | `CharField(64)` | Non-null | — | `unique=True`, `db_index=True`; HMAC-SHA256 hex digest |
| `scopes` | `ArrayField(CharField(32))` | Non-null | — | Both `full_access` and `sending_access` are valid; a key may carry both, and `full_access` is a superset that includes sending ([ADR-0013](../decisions/0013-api-key-lifecycle-scope-and-expiry.md)) |
| `created_by` | `ForeignKey(User)` | Nullable | `None` | `on_delete=SET_NULL`; creator user |
| `created_at` | `DateTimeField` | Non-null | `auto_now_add` | Creation timestamp |
| `updated_at` | `DateTimeField` | Non-null | `auto_now` | Last modification timestamp |
| `last_used_at` | `DateTimeField` | Nullable | `None` | Last successful authentication timestamp; refreshed at most once per 5 minutes |
| `expires_at` | `DateTimeField` | Nullable | `None` | Optional hard expiration timestamp; computed server-side from `expires_in_days` (`1`–`3650`), and `None` means never ([ADR-0013](../decisions/0013-api-key-lifecycle-scope-and-expiry.md)) |
| `revoked_at` | `DateTimeField` | Nullable | `None` | Set upon manual revocation; only `OWNER`/`ADMIN` may revoke ([ADR-0013](../decisions/0013-api-key-lifecycle-scope-and-expiry.md)) |
| `revoked_by` | `ForeignKey(User)` | Nullable | `None` | `on_delete=SET_NULL`; revoking user |

### `AuditEvent`

| Field | Type | Nullability | Default | Notes |
| :--- | :--- | :--- | :--- | :--- |
| `id` | `UUIDField` | Non-null | `uuid4` | Primary key |
| `workspace` | `ForeignKey(Workspace)` | Non-null | — | `on_delete=PROTECT` |
| `actor` | `ForeignKey(User)` | Nullable | `None` | `on_delete=SET_NULL` |
| `action` | `CharField(64)` | Non-null | — | `db_index=True`; event verb |
| `target_type` | `CharField(64)` | Non-null | — | Affected resource type |
| `target_id` | `UUIDField` | Nullable | `None` | Affected resource ID if applicable |
| `metadata` | `JSONField` | Non-null | `dict` | Structured event context |
| `created_at` | `DateTimeField` | Non-null | `auto_now_add` | Creation timestamp |

## Constraints

- **`User`:** `email = EmailField(unique=True)` satisfies Django's `auth.E003` `USERNAME_FIELD` check, while `UniqueConstraint(Lower("email"), name="uniq_user_email_ci")` guarantees case-insensitive email uniqueness at the database level (with lowercase normalization enforced on save and login).
- **`WorkspaceMembership`:**
  - `UniqueConstraint(fields=["user", "workspace"], name="uniq_membership_user_workspace")` ensures at most one role per `(user, workspace)`.
  - `UniqueConstraint(fields=["workspace"], condition=Q(role="OWNER"), name="uniq_workspace_single_owner")` guarantees at the PostgreSQL level that a workspace has at most one `OWNER` (single source of truth).
- **`WorkspaceInvitation`:** Partial unique constraint on `(workspace, Lower("email"))` where `accepted_at IS NULL AND revoked_at IS NULL` prevents duplicate open invitations for the same email in one workspace. Because expired rows still have `accepted_at IS NULL AND revoked_at IS NULL`, the invite-creation service must mark any expired open invite (`expires_at <= now()`) for `(workspace, Lower(email))` with `revoked_at = now()` inside the same `transaction.atomic()` before inserting a new invitation.
- **`ApiKey.prefix`:** Intentionally **non-unique** (8 random hex chars after `lk_live_` / `lk_test_` = 32 bits, kept strictly for UI/log display to avoid birthday-collision errors).
- **`ApiKey.key_hash`:** `unique=True` serves as the direct O(1) authentication lookup index (`HMAC-SHA256(SERVER_PEPPER, raw_key)`) and prevents duplicate secret storage.

## Indexes

- **GIN index on `ApiKey.scopes`:** Supports fast containment filtering across PostgreSQL `ArrayField` scopes.
- **Partial index on `Workspace`:** `WHERE status = 'SUSPENDED'` accelerates admin/ops queries over suspended workspaces without indexing active tenants.
- **Partial index on `ApiKey`:** `WHERE revoked_at IS NOT NULL` isolates revoked keys cleanly for audit or cleanup queries.
- **Compound index on `AuditEvent`:** `(workspace, created_at DESC)` serves paginated workspace audit trails directly from index order.
- **Compound index on `ApiKey`:** `(workspace, prefix)` accelerates scoped workspace key listing ordered or filtered by prefix.

## On-Delete Behavior

| Relationship | `on_delete` | Rationale |
| :--- | :--- | :--- |
| `WorkspaceMembership.user -> User` | `CASCADE` | Removing a user deletes their workspace memberships |
| `WorkspaceMembership.workspace -> Workspace` | `CASCADE` | Deleting a workspace removes all associated memberships |
| `WorkspaceInvitation.workspace -> Workspace` | `CASCADE` | Deleting a workspace removes pending invitations |
| `WorkspaceInvitation.invited_by -> User` | `SET_NULL` | Preserves pending invites if the inviting admin account is deleted |
| `ApiKey.workspace -> Workspace` | `CASCADE` | Deleting a workspace deletes its scoped API keys |
| `AuditEvent.workspace -> Workspace` | `PROTECT` | Prevents accidental workspace deletion while audit records exist |
| `AuditEvent.actor -> User` | `SET_NULL` | Preserves audit attribution history after user deletion |
| `ApiKey.created_by -> User` / `ApiKey.revoked_by -> User` | `SET_NULL` | Preserves API key lifecycle records when staff/member accounts are deleted |
| `WorkspaceMembership.created_by -> User` | `SET_NULL` | Preserves existing team memberships if the inviting admin account is deleted |

`AuditEvent.workspace` uses `PROTECT` rather than `CASCADE` or `SET_NULL` because the security and compliance audit trail must survive accidental workspace deletion. Tenant-facing deletion transitions a workspace to `SUSPENDED` (or archives it); hard deletion is restricted to a staff-only retention purge executed only after exporting/purging expired `AuditEvent` rows beyond the compliance window.

## Ownership Invariant

- `WorkspaceMembership` is the **single source of truth** for workspace ownership and roles (`OWNER`, `ADMIN`, `DEVELOPER`, `ACCOUNTANT`, `VIEWER`; see [ADR-0008](../decisions/0008-workspace-ownership-and-lifecycle.md)).
- The PostgreSQL partial unique constraint `uniq_workspace_single_owner` (`condition=Q(role="OWNER")`) enforces **at most one `OWNER`** at the database level; **at least one `OWNER`** is guaranteed by service logic: `create_workspace()` always creates the initial `OWNER` row inside `transaction.atomic()`, `update_role()`/`remove_member()` forbid demoting or removing `OWNER`, and `delete_user()` blocks deleting any `User` holding an `OWNER` membership on a non-archived workspace until ownership is transferred or the workspace is `ARCHIVED` (per [ADR-0011](../decisions/0011-suspended-workspace-recovery-and-archiving.md)). Multiple `ADMIN`s per workspace are allowed.
- When removing a non-`OWNER` member, the service queries active `ApiKey` rows where `created_by == target_user` and returns them to the acting `OWNER`/`ADMIN` with an explicit option to revoke selected keys in the same action (keys belong to the workspace and are not silently auto-revoked).
- Ownership transfer runs inside `transaction.atomic()` in `accounts/features/workspaces/services.py`: it locks the workspace's `OWNER` and target `WorkspaceMembership` rows with `select_for_update()`, demotes the outgoing `OWNER` to `ADMIN`, and promotes the target member to `OWNER` (always updating the old `OWNER` first so `uniq_workspace_single_owner` is never transiently violated).

## Explicitly Out of Scope

The following tables and capabilities are intentionally omitted from this P0 schema and deferred to later design documents or ADRs:

- `mail.*` and `billing.*` tables ([`email-delivery.md`](email-delivery.md), [`billing.md`](billing.md), [`workers/README.md`](workers/README.md))
- MFA, TOTP, and OAuth `SocialAccount` models
- KYC / business license document attachment tables (initial onboarding review uses `Workspace.status` + admin review notes)
- `StripeCustomer` or Stripe billing models (local payment rails are deferred to `billing`)

## Cross-Links

- [ADR-0001: Modular Monolith](../decisions/0001-modular-monolith.md)
- [ADR-0002: Dashboard Session Auth](../decisions/0002-dashboard-auth-sessions.md)
- [ADR-0005: Tenancy Model](../decisions/0005-tenancy-model.md)
- [ADR-0007: Direct `key_hash` Lookup & Sandbox Keys](../decisions/0007-api-key-lookup-and-sandbox-keys.md)
- [ADR-0008: Workspace Ownership & Lifecycle](../decisions/0008-workspace-ownership-and-lifecycle.md)
- [ADR-0010: Lakio Naming & Key Prefixes](../decisions/0010-lakio-naming-and-key-prefixes.md)
- [ADR-0011: Suspended Recovery, Archiving & Key Removal](../decisions/0011-suspended-workspace-recovery-and-archiving.md)
- [Domain Glossary](../../product/domain-glossary.md)
