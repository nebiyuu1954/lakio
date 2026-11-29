- **Status:** accepted
- **Last reviewed:** 2026-11-28
- **Owner:** unassigned

# Coding Standards & Engineering Rules

Standards governing all Python, Django, DRF, and documentation changes in this repository.

## Tooling & Automated Checks

- **Lint & Formatting (`ruff`):** Format and lint all Python modules with `ruff` before commit. Keep functions small, type-annotated, and single-purpose.
- **Static Type Checking (`mypy`):** Type-annotate all service functions, facade DTOs (`@dataclass(frozen=True)`), and task signatures using `django-stubs` and `djangorestframework-stubs`.
- **Module Boundaries (`import-linter`):** Cross-app Python imports between `accounts`, `mail`, and `billing` are forbidden except through `<app>/facade.py` ([ADR-0001](../architecture/decisions/0001-modular-monolith.md)).
- **Schema & API Hygiene:** CI verifies `python manage.py makemigrations --check --dry-run` and `drf-spectacular` schema validity (`--fail-on-warn`).

## Naming & Domain Conventions

Use our canonical domain terminology ([`../product/domain-glossary.md`](../product/domain-glossary.md)):

- Always use **`Workspace`** (never `Project`, avoiding Plunk naming and Django project confusion).
- Always use **`Message`** for email records (never ambiguous `Email` model names) and **`EmailEvent`** for mail lifecycle/tracking events.
- Tenant queries must invoke `.for_workspace(workspace)` rather than ad-hoc `Model.objects.filter(...)` or bare `.get(pk=...)` ([ADR-0005](../architecture/decisions/0005-tenancy-model.md)).

**Model methods stay small** (`ApiKey.is_active()`, `Workspace.is_writable()`). Cross-model orchestration, transaction boundaries, and state transitions live in `<app>/features/<feature>/services.py` (per [`application-structure.md`](../architecture/backend/application-structure.md)). Do not grow large `save()` overrides or fat model methods.

## Standard Error Envelope

Every error response returned by DRF (`4xx`/`5xx`) must conform to the canonical JSON error envelope:

```json
{
  "code": "ERROR_CODE",
  "message": "Human-readable explanation",
  "details": {},
  "request_id": "uuid-correlation-id"
}
```

Do not emit raw unhandled stack traces or ad-hoc per-view error shapes.

## Commits, ADRs & Documentation Updates

- **Commit format:** Conventional Commits (`feat:`, `fix:`, `docs:`, `chore:`, `refactor:`, `test:`). One cohesive slice per PR/commit series.
- **ADR requirement:** Cross-cutting decisions (app boundaries, auth, tenancy, API style, queues, billing/provider integrations) require an ADR under [`../architecture/decisions/`](../architecture/decisions/README.md) before code merges.
- **Keep docs synchronized:** Whenever an accepted ADR or domain rule changes, update the affected architecture doc, `docs/product/domain-glossary.md`, and the status table in [`../README.md`](../README.md) in the same change set.
