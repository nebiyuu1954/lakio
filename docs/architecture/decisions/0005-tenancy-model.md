- **Status:** accepted
- **Last reviewed:** 2026-11-27
- **Owner:** unassigned

> **Extended by [ADR-0008](0008-workspace-ownership-and-lifecycle.md):** Adds the `OWNER` role invariant and the four-state `Workspace.status` lifecycle (`SANDBOX`, `PENDING_REVIEW`, `ACTIVE`, `SUSPENDED`) backing `is_disabled`.

# ADR-0005: Workspace Tenant Boundary & Mandatory QuerySet Scoping

- **Status:** Accepted
- **Date:** 2026-11-27

## Context

In our Plunk research snapshot ([`authorization-and-tenancy.md`](../../research/plunk/workflows/authorization-and-tenancy.md)), multi-tenancy relies on an `X-Project-Id` header populated from browser `localStorage` and manual `where: { projectId }` filters on every service query. While most Plunk controllers pass `projectId`, `ActiveProjectProvider` has an explicit mount-race where requests fire before `activeProjectId` is initialized, internal helper functions such as `EmailService.sendTransactionalEmail` omit `projectId` guards, and `Projects.ts` checks `disabled` against `X-Project-Id` while mutating `req.params.id`.

## Decision

Adopt `Workspace` as the strict tenant boundary across all three modular-monolith apps:

- **Schema rule:** Every tenant-owned model has a non-null `workspace` ForeignKey to `accounts.Workspace` inside our single PostgreSQL schema ([ADR-0001](0001-modular-monolith.md)).
- **Explicit routing rule:**
  - Dashboard endpoints embed the workspace in the URL path (`/workspaces/<uuid:workspace_id>/...`), removing `localStorage` header races and multi-tab project confusion.
  - Public developer API endpoints (`/v1/*`) derive the single owning `Workspace` exclusively from the authenticated `ApiKey` ([ADR-0003](0003-api-key-hashing.md)) and ignore any client-supplied workspace parameters.
- **QuerySet enforcement:** All queries against tenant-owned models must pass through the shared `for_workspace(workspace)` QuerySet/manager helper (and facade accessors). Direct un-scoped `Model.objects.get(id=...)` calls are prohibited in request/task handlers.
- **Disabled workspace enforcement:** DRF permissions must block state-changing methods (`POST`, `PUT`, `PATCH`, `DELETE`) whenever the resolved target `workspace.is_disabled` is `True` (fixing Plunk's `X-Project-Id` vs. `:id` mismatch).
- **Mandatory isolation tests:** Every PR adding or changing a tenant-owned endpoint or Celery task must include cross-tenant tests verifying `403`/`404` when `Workspace A` targets `Workspace B` records or when an unauthorized role mutates a disabled workspace.

## Consequences

- **Positive:** Prevents silent cross-tenant IDOR bugs via structural QuerySet conventions, eliminates `X-Project-Id` browser race conditions, and keeps read/write disabled-state enforcement consistent with URL targets.
- **Negative:** Requires custom manager plumbing across `mail` and `billing` models and disciplined code review to prevent direct `.objects` bypasses.
- **Neutral:** Cross-app `mail`/`billing` code receives validated `Workspace` context via `accounts/facade.py` rather than importing `accounts.models` directly.

## Alternatives Considered

- **`django-tenants` schema-per-tenant:** Rejected due to migration scaling overhead and violation of Blueprint Revision 2 (`One PostgreSQL schema`).
- **Mutable `X-Project-Id` header (Plunk pattern):** Rejected due to frontend mount races, cross-tab leaks, and parameter/header split bugs (`Projects.ts`).

## Links to Affected Docs

- [`../backend/authorization-and-tenancy.md`](../backend/authorization-and-tenancy.md)
- [`../backend/database-design.md`](../backend/database-design.md)
- [`../../research/plunk/workflows/authorization-and-tenancy.md`](../../research/plunk/workflows/authorization-and-tenancy.md)

## Decision Confirmed

Confirmed 2026-11-27. FK behavior: `CASCADE` on tenant-owned rows, `PROTECT` on `AuditEvent.workspace`.
