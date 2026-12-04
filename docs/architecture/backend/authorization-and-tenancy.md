- **Status:** accepted
- **Last reviewed:** 2026-12-04
- **Owner:** Nebiyu
- **Implementation:** partial

# Authorization and Multi-Tenancy Design

This document specifies the target authorization and tenancy design elaborating [ADR-0005](../decisions/0005-tenancy-model.md), [ADR-0007](../decisions/0007-api-key-lookup-and-sandbox-keys.md) (superseding [ADR-0003](../decisions/0003-api-key-hashing.md)), [ADR-0008](../decisions/0008-workspace-ownership-and-lifecycle.md), [ADR-0009](../decisions/0009-p0-delivery-core-scope.md), [ADR-0010](../decisions/0010-lakio-naming-and-key-prefixes.md), and [ADR-0011](../decisions/0011-suspended-workspace-recovery-and-archiving.md). It is NOT a description of what Plunk does; see [`docs/research/plunk/workflows/authorization-and-tenancy.md`](../../research/plunk/workflows/authorization-and-tenancy.md) for that.

## Role Permission Matrix

| Action | Viewer | Developer | Accountant | Admin | Owner |
| :--- | :---: | :---: | :---: | :---: | :---: |
| View workspace overview & aggregate usage analytics | ❌ | ❌ | ✅ | ✅ | ✅ |
| View message delivery logs, API logs & Sandbox Inbox (P0) | ✅ | ✅ | ❌ | ✅ | ✅ |
| Send transactional or Sandbox Inbox messages (P0) | ❌ | ✅ | ❌ | ✅ | ✅ |
| Manage verified domains, DKIM/SPF/DMARC & webhooks (P0) | ❌ | ✅ | ❌ | ✅ | ✅ |
| View & override per-tenant suppressions (P0) | ❌ | ✅ | ❌ | ✅ | ✅ |
| *(P1 `marketing`, deferred per ADR-0009)* Manage templates, contacts, segments & campaigns | ❌ | ✅ | ❌ | ✅ | ✅ |
| View billing wallet balance, usage ledger & VAT invoices | ❌ | ❌ | ✅ | ✅ | ✅ |
| Upload payment receipts & manage billing settings | ❌ | ❌ | ✅ | ✅ | ✅ |
| List `ApiKey` metadata (`prefix`, `scopes`, `last_used_at`, never secret) | ❌ | ✅ | ❌ | ✅ | ✅ |
| Issue `sending_access` API keys | ❌ | ✅ | ❌ | ✅ | ✅ |
| Revoke any API key (ADR-0013 target) | ❌ | ❌ | ❌ | ✅ | ✅ |
| Issue `full_access` API keys | ❌ | ❌ | ❌ | ✅ | ✅ |
| Manage members (`ADMIN` / `DEVELOPER` / `ACCOUNTANT` / `VIEWER`) & view audit log | ❌ | ❌ | ❌ | ✅ | ✅ |
| Transfer workspace ownership & delete/archive workspace | ❌ | ❌ | ❌ | ❌ | ✅ |

> **Notes:** `WorkspaceMembership` is the single source of truth for roles (`OWNER`, `ADMIN`, `DEVELOPER`, `ACCOUNTANT`, `VIEWER`). Exactly one `OWNER` per workspace is enforced at the database level via a partial unique index (`uniq_workspace_single_owner`), while multiple `ADMIN`s are allowed; no `ADMIN` may demote or remove the `OWNER`. `Accountant` sees billing and aggregate usage dashboards but never inspects message bodies, recipients, or contact PII. `Viewer` and `Developer` intentionally inspect message delivery logs/API logs without accessing workspace billing/overview aggregates (`Accountant`/`Admin`/`Owner`). Only `Owner` and `Admin` may issue `full_access` API keys. A key may carry both `sending_access` and `full_access`; `full_access` is a superset that includes sending ([ADR-0013](../decisions/0013-api-key-lifecycle-scope-and-expiry.md)). Only `Owner` and `Admin` may revoke any API key, including a `sending_access` key created by a `Developer`; `Developer` may still create `sending_access` keys. When removing a member, the UI/API lists active `ApiKey` rows where `created_by == target_user` and offers to revoke selected keys in the same action ([ADR-0011](../decisions/0011-suspended-workspace-recovery-and-archiving.md)). *(In v2 when the `marketing` app launches per [ADR-0009](../decisions/0009-p0-delivery-core-scope.md), a `MARKETER` role will be added so marketing staff manage templates/contacts/campaigns without API key or DNS access.)* Workspace name, member count, and API key count remain visible in workspace settings to all roles.

## Two Authentication Planes

1. **Dashboard plane:** Human users authenticate with Django server-side sessions and explicit CSRF enforcement ([ADR-0002](../decisions/0002-dashboard-auth-sessions.md)).
2. **Public API plane:** Integrations authenticate with `Authorization: Bearer lk_live_<32 hex>` (or `lk_test_<32 hex>` for Sandbox Inbox) verified via direct `HMAC-SHA256(pepper, raw_key)` `key_hash` lookup and explicit scopes ([ADR-0007](../decisions/0007-api-key-lookup-and-sandbox-keys.md), [ADR-0010](../decisions/0010-lakio-naming-and-key-prefixes.md)).

Neither plane alone is sufficient for authorization:
- Every dashboard request must resolve a tuple of `(User, Workspace, WorkspaceMembership.role)`.
- Every public API request must resolve `(Workspace, ApiKey.scopes)`.

## `WorkspaceScopedMixin` & `WorkspaceScopedModel` Pattern

Every tenant-owned model in `mail`, `billing`, and `accounts` (`WorkspaceMembership`, `ApiKey`, `AuditEvent`) inherits `WorkspaceScopedMixin` (so every tenant query uses `WorkspaceQuerySet.for_workspace()`). Standard tenant-owned records inherit `WorkspaceScopedModel` (`on_delete=CASCADE`), while `AuditEvent` inherits `WorkspaceScopedMixin` directly and declares `workspace = models.ForeignKey("accounts.Workspace", on_delete=models.PROTECT)` so Django raises no field clash and workspace deletion cannot silently drop audit logs. Leaving a tenant-owned model outside `WorkspaceScopedMixin` is a defect caught in code review and metaprogramming tests.

```python
import uuid
from django.db import models


class WorkspaceQuerySet(models.QuerySet):
    def for_workspace(self, workspace):
        workspace_id = getattr(workspace, "id", workspace)
        return self.filter(workspace_id=workspace_id)


class WorkspaceScopedMixin(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    objects = WorkspaceQuerySet.as_manager()

    class Meta:
        abstract = True


class WorkspaceScopedModel(WorkspaceScopedMixin):
    workspace = models.ForeignKey("accounts.Workspace", on_delete=models.CASCADE)

    class Meta:
        abstract = True
```

## Layered DRF Permission Classes & Tenant Enforcement Reality

`.for_workspace()` is a **query helper, not a runtime lock**—it cannot physically stop a developer from writing `Model.objects.get(...)`. True tenant isolation relies on **four combined controls**: (1) mandatory `.for_workspace()` inside dedicated feature selectors/services (never bare `.objects.get()` in views or tasks), (2) mandatory workspace-scoped lookup of **every related ID in request bodies** (`create`, `update`, and `duplicate`—never `PrimaryKeyRelatedField(queryset=Model.objects.all())`), with a cross-tenant `404` test for each ID field, (3) code review / static lint checks for unscoped queries, and (4) mandatory cross-workspace tests on every endpoint and Celery task.

### Allowed Unscoped Query Exceptions

The **only** permitted exceptions to `.for_workspace()` are pre-tenant or platform-wide entrypoints where the workspace is derived from the verified record itself or runs across all tenants:

1. **API key authentication (`ApiKeyAuthentication`):** Looks up `ApiKey` by `key_hash = HMAC-SHA256(pepper, raw_key)` (with `select_related("workspace")`) to derive `request.auth` and `workspace`.
2. **Invitation acceptance:** Looks up `WorkspaceInvitation` by `token_hash = HMAC-SHA256(SERVER_PEPPER, raw_token)` before the invitee joins the workspace.
3. **Inbound SES/SNS webhooks:** Looks up `Message` by provider `ses_message_id` (or verifies SNS signature first) to resolve `workspace_id`, then scopes all subsequent writes by that `workspace_id`.
4. **Platform background sweepers & retention jobs:** Celery Beat tasks (e.g., pruning expired invitations, stuck-message recovery, compliance `AuditEvent` export/purge) that explicitly iterate/group by `workspace_id`.

Authorization is composed from DRF permission classes (using frozen DTOs across app boundaries via `accounts/facade.py`, while `accounts` permissions read `WorkspaceMembershipDTO` from `accounts`'s own selector):

```python
from rest_framework.exceptions import NotFound
from rest_framework.permissions import BasePermission, IsAuthenticated  # built-in first layer
from accounts.facade import get_workspace_context  # returns frozen WorkspaceContextDTO


class IsWorkspaceMember(BasePermission):
    def has_permission(self, request, view):
        if getattr(request, "auth", None) is not None:
            # ApiKeyAuthentication attaches resolved ApiKey (with workspace status) onto request.auth
            request.workspace_ctx = request.auth.to_workspace_ctx()  # frozen DTO: (workspace_id, status, is_disabled)
            request.membership_role = None
            return self._check_not_disabled(request, view)
        workspace_id = view.kwargs.get("workspace_id")
        ctx = get_workspace_context(request.user.id, workspace_id)
        if ctx is None:
            # Raise NotFound directly so DRF returns 404 before the view runs (returning False gives 403)
            raise NotFound("Workspace not found.")
        request.workspace_ctx = ctx
        request.membership_role = ctx.role
        return self._check_not_disabled(request, view)

    def _check_not_disabled(self, request, view):
        if request.method in ("POST", "PUT", "PATCH", "DELETE") and request.workspace_ctx.is_disabled:
            # ADR-0011: while SUSPENDED (but never ARCHIVED), allowlisted remediation views may proceed
            if (
                request.workspace_ctx.status == "SUSPENDED"
                and getattr(view, "allow_when_suspended", False)
            ):
                return True
            self.message = "Workspace is suspended or archived."
            return False
        return True


def HasWorkspaceRole(*allowed_roles: str):
    class _RolePermission(BasePermission):
        def has_permission(self, request, view):
            role = getattr(request, "membership_role", None)
            if role is None:
                return False
            return role in allowed_roles

    return _RolePermission
```

*(Note: `IsAuthenticated` runs first on dashboard endpoints; public `/v1/*` endpoints pair `ApiKeyAuthentication` with workspace disabled-state verification and explicit scope checks instead of `WorkspaceMembership`.)*

## Workspace Resolution Sources

| Surface | Authoritative `Workspace` Source | Disallowed Sources |
| :--- | :--- | :--- |
| Dashboard API | `workspace_id` UUID path converter in URL (`/workspaces/<uuid:workspace_id>/...`) | Never headers (`X-Project-Id`), `localStorage`, or query parameters |
| Public Developer API (`/v1/*`) | `ApiKey.workspace` derived from hashed `Bearer` secret | Never URL path overrides, request body fields, headers, or query params |

This explicitly diverges from Plunk's `X-Project-Id` header approach to eliminate mount races and cross-tab tenant mixups (see [ADR-0005](../decisions/0005-tenancy-model.md)).

## Cross-Tenant Test Matrix

Two-assertion rule for every test case:
- Cross-workspace requests (unknown workspace membership or referencing another workspace's child resource ID) must return **`404` (never `403`, to avoid existence leaks)**.
- Valid-workspace role denial, scope denial, or disabled-workspace write attempts must return **`403`**.
- **Both** `404` and `403` responses must serialize using the standard error envelope (`{code, message, details, request_id}`).

| Test Scenario | Caller Context | Target | Expected HTTP Status & Assertion |
| :--- | :--- | :--- | :--- |
| Member of Workspace A reads Workspace B | User Session (`Admin` in A) | `/workspaces/<B>/...` | `404` + standard error envelope |
| Member of Workspace A mutates Resource owned by B | User Session (`Admin` in A) | Resource `id` from B under `/workspaces/<A>/...` | `404` + standard error envelope |
| API Key for Workspace A references Resource owned by B | `ApiKey` (`full_access` in A) | `/v1/...` with Resource `id` from B | `404` + standard error envelope |
| `Viewer` triggers send / mutates domain | User Session (`Viewer` in A) | `/workspaces/<A>/...` write action | `403` + standard error envelope |
| `Developer` manages billing or issues `full_access` key | User Session (`Developer` in A) | Billing or `full_access` key creation in A | `403` + standard error envelope |
| `Accountant` reads message logs or recipient data | User Session (`Accountant` in A) | Messages / logs endpoint in A | `403` + standard error envelope |
| `sending_access` API key accesses domains or webhooks | `ApiKey` (`sending_access` in A) | Non-send `/v1/*` endpoint in A | `403` + standard error envelope |
| Disabled/suspended workspace receives general write request | `Admin` Session or `full_access` Key in A | `POST`/`PUT`/`PATCH`/`DELETE` (non-allowlisted) when `A.status` is `SUSPENDED` or `ARCHIVED` | `403` + standard error envelope |
| Suspended workspace receives recovery write | `Owner`/`Admin`/`Accountant` Session in A | Revoke API key, remove member, or upload payment receipt when `A.status == SUSPENDED` (`allow_when_suspended=True`) | `200`/`204` (blocked with `403` if `A.status == ARCHIVED`) |
| Non-active workspace triggers live SES send | `ApiKey` (`lk_live_`) in A | Live `/v1/emails` send when `A.status` is `SANDBOX` or `PENDING_REVIEW` | `403` + standard error envelope (`lk_test_` Sandbox Inbox keys still allowed) |

The set grows linearly with the API. Every new endpoint that accepts a workspace-owned ID adds exactly one row.

## `for_workspace()` Metaprogramming Verification Test

To enforce structural scoping automatically across future models, `backend/tests/test_workspace_scoping.py` implements a **bidirectional** metaprogramming check that:

1. Walks all installed Django models via `apps.get_models()`:
   - **Forward check:** Every model where `issubclass(m, WorkspaceScopedMixin)` must define a non-null `workspace` ForeignKey to `accounts.Workspace` and expose `.for_workspace()`.
   - **Reverse check:** Every model in `accounts`, `mail`, and `billing` that declares a `workspace` ForeignKey field **must** inherit `WorkspaceScopedMixin` (preventing a developer from adding a raw `workspace` FK while skipping the scoped manager).
2. Instantiates sample rows in two separate workspaces (`Workspace A` and `Workspace B`) and asserts `model.objects.for_workspace(workspace_a)` returns only `Workspace A`'s row even when filtered by `Workspace B`'s primary key.

## Background Job Rules

1. Every Celery task signature carries explicit `workspace_id` and `object_id` arguments.
2. Each task re-verifies `object.workspace_id == workspace_id` via `for_workspace(workspace_id)` inside the task body.
3. Each task re-checks `workspace.status == ACTIVE` (and `!workspace.is_disabled`) directly against PostgreSQL before performing any external SES call (`lk_test_` Sandbox Inbox tasks never call SES).
4. Workers never rely on Redis caches for tenancy or disabled-state enforcement.
5. Services schedule tasks strictly inside `transaction.on_commit()` hooks so workers never observe uncommitted records.

These rules exist because Plunk's investigation (Task 3) showed that a revoked key or disabled project could remain valid through a 60-second Redis cache window. Our design gives up that cache entirely in the auth path; correctness over speed.

## Cross-Links

- [ADR-0002: Dashboard Session Authentication](../decisions/0002-dashboard-auth-sessions.md)
- [ADR-0005: Tenancy Model](../decisions/0005-tenancy-model.md)
- [ADR-0006: Background Jobs (Proposed)](../decisions/0006-background-jobs.md)
- [ADR-0007: Direct `key_hash` Lookup & Sandbox Keys](../decisions/0007-api-key-lookup-and-sandbox-keys.md)
- [ADR-0008: Workspace Ownership & Lifecycle](../decisions/0008-workspace-ownership-and-lifecycle.md)
- [ADR-0010: Lakio Naming & Key Prefixes](../decisions/0010-lakio-naming-and-key-prefixes.md)
- [ADR-0011: Suspended Recovery, Archiving & Key Removal](../decisions/0011-suspended-workspace-recovery-and-archiving.md)
- [Plunk Research: Authorization & Tenancy](../../research/plunk/workflows/authorization-and-tenancy.md)
- [Domain Glossary](../../product/domain-glossary.md)
