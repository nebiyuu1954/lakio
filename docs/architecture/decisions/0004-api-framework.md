- **Status:** accepted
- **Last reviewed:** 2026-11-27
- **Owner:** unassigned

# ADR-0004: Django REST Framework for Public and Dashboard APIs

- **Status:** Accepted
- **Date:** 2026-11-27

## Context

Blueprint Revision 2 deliberately left open a single framework choice between **Django REST Framework (DRF)** and **Django Ninja** for exposing both the internal dashboard endpoints and the public developer `/v1/*` API, noting that we must pick one and freeze it before writing code.

We need strong OpenAPI schema generation (`TypeScript` client generation compatibility), mature authentication/permission composability across two distinct auth planes (Django sessions vs. HMAC-hashed API keys), built-in rate limiting/throttling, pagination/filtering primitives, and straightforward onboarding with standard Django conventions.

## Decision

Standardize on **Django REST Framework (DRF)** for **both** the public developer API (`/v1/*`) and the dashboard API:

- **OpenAPI generation:** Use `drf-spectacular` as the canonical OpenAPI schema generator (supporting typed TypeScript frontend client generation and CI schema drift checks).
- **Filtering:** Use `django-filter` integrated with DRF filter backends.
- **Authentication & Authorization:** Implement explicit DRF `BaseAuthentication` classes (`SessionAuthentication` for dashboard vs. `ApiKeyAuthentication` for public API) and custom `BasePermission` classes (`IsWorkspaceMember`, role/scope/disabled checks) cleanly per endpoint surface.
- **Rate limiting:** Use DRF throttling (`SimpleRateThrottle` / custom Redis-backed workspace throttles) as the default rate-limiting mechanism.
- **Validation & Async stance:** Use DRF serializers (no separate Pydantic schema layer across HTTP views); partial async views/helpers may be used selectively only where beneficial, as standard DRF sync views handle I/O cleanly behind Gunicorn/Uvicorn workers and offload heavy mail work to Celery.

## Consequences

- **Positive:** Battle-tested permission/authentication/throttling ecosystem natively aware of Django `SessionMiddleware` and `HttpRequest`; rich `drf-spectacular` OpenAPI ecosystem; widely understood by Django engineers; single unified API framework across both surfaces.
- **Negative:** More verbose serializer boilerplate than Django Ninja for simple CRUD endpoints; mixed sync/async DRF ergonomics require discipline.
- **Neutral:** Replaces TypeScript/Zod runtime schemas from Plunk with DRF serializers + `drf-spectacular` generated OpenAPI contracts.

## Alternatives Considered

- **Django Ninja:** Strong Python type hints and fast Pydantic validation, but smaller middleware/DRF-style permission ecosystem around dual Django session + custom scoped API key surfaces and less mature third-party filtering/throttling ecosystem compared to DRF + `drf-spectacular`.
- **FastAPI sidecar:** Splits ORM/session state or duplicates database access across frameworks; rejected for the same modular-monolith reasons as splitting services early ([ADR-0001](0001-modular-monolith.md)).

## Links to Affected Docs

- [`../system-overview.md`](../system-overview.md)
- [`../backend/api/README.md`](../backend/api/README.md)
- [`../backend/authorization-and-tenancy.md`](../backend/authorization-and-tenancy.md)
- [`../../development/coding-standards.md`](../../development/coding-standards.md)
