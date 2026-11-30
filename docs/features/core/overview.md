- **Status:** accepted
- **Last reviewed:** 2026-11-30
- **Owner:** unassigned

# Core Technical Primitives (`backend/core/`)

`core/` contains shared, business-agnostic building blocks imported by `accounts`, `mail`, and `billing` (while `import-linter` forbids `core` from importing any domain app).

## What This Feature Does

1. **Tenant Scoping Mixins ([tenancy.py](../../../backend/core/tenancy.py)):**
   - `WorkspaceQuerySet.for_workspace(workspace)` and `WorkspaceManager.for_workspace(workspace)` scope ORM queries to a single `Workspace` (accepting a `Workspace` instance, `UUID`, or UUID string, and returning `.none()` if `None` is passed).
   - `WorkspaceScopedMixin` provides a `UUIDField` primary key and attaches `objects = WorkspaceManager()`.
   - `WorkspaceScopedModel` adds `workspace = ForeignKey("accounts.Workspace", on_delete=models.CASCADE)`. Models needing `PROTECT` (like `AuditEvent`) inherit `WorkspaceScopedMixin` directly and declare their own `workspace` FK.
2. **Request Correlation ([middleware.py](../../../backend/core/middleware.py)):**
   - `RequestIDMiddleware` runs first in `MIDDLEWARE`. If the client supplies a valid UUID in `X-Request-ID`, it normalizes and reuses it; otherwise it generates a fresh `uuid4()`.
   - Stores the ID on `request.request_id` and in a `contextvars.ContextVar` (`get_current_request_id()`, reset in `finally`), and echoes `X-Request-ID` on every HTTP response.
3. **Canonical DRF Error Envelope & `DomainError` ([exceptions.py](../../../backend/core/exceptions.py)):**
   - `DomainError` lets services and domain logic raise typed, HTTP-agnostic errors (`code`, `message`, `status_code`, `details`) without importing DRF views.
   - `custom_exception_handler` translates `DomainError`, DRF `APIException`s (`ValidationError`, `AuthenticationFailed`, `PermissionDenied`, `NotFound`, `Throttled`), Django `Http404`/`PermissionDenied`, and unhandled Python `500` exceptions into the single canonical JSON envelope (`{code, message, details, request_id}`), even when `DEBUG=True`.

## Decisions & Rejected Alternatives

| Component | Decision Made | Alternatives Considered & Why Rejected |
| :--- | :--- | :--- |
| **Tenant QuerySet Mixin** | Single PostgreSQL schema with `WorkspaceScopedMixin` + `.for_workspace()` + bidirectional metaprogramming test (`ADR-0005`). | **Schema-per-tenant (`django-tenants`):** migration overhead across thousands of tenants. **Plunk `X-Project-Id` + manual Prisma filters:** caused mount races and omitted filters. |
| **Error Envelope** | Custom DRF `custom_exception_handler` + `DomainError` (`coding-standards.md`). | **DRF default handler:** emits inconsistent `{"detail": "..."}` vs. `{field: [...]}` shapes and falls back to HTML tracebacks on `500`. |
| **Correlation ID** | Validate incoming `X-Request-ID` as a strict UUID or generate `uuid4()`. | **Accepting arbitrary `X-Request-ID` strings:** allows log/header injection and malformed non-UUID `request_id` values in JSON responses. |
| **Unhandled `500` in Dev** | Always return JSON `INTERNAL_ERROR` + log traceback on DRF routes (even in `DEBUG=True`). | **Django HTML debug page in dev:** hides real production JSON error behavior during local frontend/API testing. |

## Cross-Links

- [ADR-0005: Workspace Tenant Boundary](../../architecture/decisions/0005-tenancy-model.md)
- [Authorization & Tenancy Design](../../architecture/backend/authorization-and-tenancy.md)
- [Coding Standards](../../development/coding-standards.md)
- [Core JSON Request / Response Scenarios](request-response.md)
