- **Status:** accepted
- **Last reviewed:** 2026-12-06
- **Owner:** Nebiyu

# Coding Standards and Testing

The rules every change follows, and what its tests must prove. How to run the checks is in [`local-setup.md`](local-setup.md#checks); the security checklist is in [`security-guidelines.md`](security-guidelines.md).

## Code rules

**Backend (Python, Django, DRF)**

- **Formatting and lint:** `ruff`. Keep functions small, typed, and single-purpose.
- **Types:** `mypy` with the Django and DRF stubs. Every service function, facade data object (frozen dataclass), and task is typed.
- **App boundaries:** `accounts`, `mail`, and `billing` may import each other only through `<app>/facade.py`, checked by `import-linter` ([ADR-0001](../architecture/decisions/0001-modular-monolith.md)).
- **Where logic lives, errors, transactions:** follow [`conventions.md`](../architecture/backend/conventions.md). Every error uses the [standard error format](../architecture/backend/conventions.md#error-format); no stack traces or one-off shapes.
- **Tenant queries** always go through `.for_workspace(workspace)` ([`tenancy.md`](../architecture/tenancy.md)).
- **Schema hygiene:** no missing migrations, and the OpenAPI schema builds without warnings.

**Frontend (React, TypeScript):** strict types with no `any`, ESLint boundary rules, Prettier. Layout and conventions: [`structure-and-conventions.md`](../architecture/frontend/structure-and-conventions.md).

**Names:** use the [glossary](../product/domain-glossary.md) terms everywhere (`Workspace`, `Message`, `EmailEvent`, `lk_live_` / `lk_test_`).

## Changes, decisions, and docs

- **Commits:** format, types, scopes, and batching live in [`CONTRIBUTING.md`](../../CONTRIBUTING.md#commits-and-workflow). Agents never commit.
- **ADR first** for cross-cutting decisions (app boundaries, auth, tenancy, API style, queues, billing or provider integrations), in [`../architecture/decisions/`](../architecture/decisions/README.md).
- **Docs in the same change:** update the feature file, any affected architecture doc or glossary entry, and bump `Last reviewed` ([`../README.md`](../README.md)).

## What tests must prove

Write and run tests for every change to authentication, permissions, tenancy, webhooks, and billing. Never delete, skip, or weaken an assertion to make a suite pass.

**Backend (`pytest`)**

- Runs against **real PostgreSQL**, never SQLite, so case-insensitive uniqueness, partial unique indexes, and row locking behave as in production.
- **Tenant isolation:** `backend/tests/test_workspace_scoping.py` checks every workspace-owned model automatically. Every endpoint also tests `404` for another workspace's data and `403` for the wrong role or a disabled workspace, using the standard error format.
- **Security paths:** sessions, CSRF on logged-out forms, single-use tokens and their expiry, ownership transfer locking, and the `SUSPENDED` recovery actions ([ADR-0011](../architecture/decisions/0011-suspended-workspace-recovery-and-archiving.md)).
- **Background jobs (from M1):** prove jobs are queued only after the database commit, using Django's after-commit test helper rather than Celery's run-immediately mode.
- **External services (from M1):** AWS SES and SNS are always mocked; tests never call real AWS.
- **Shared fixtures:** `backend/conftest.py` offers `make_workspace` and `make_api_key`, so app test suites such as `apps/mail/tests/` can build workspaces and keys without importing another app's models (which the import rules forbid).
- Each feature's own test list lives in its feature file under "Tests that prove it".

**Frontend (Vitest + React Testing Library)** tests live beside each feature in `__tests__/`. What they cover is in [`structure-and-conventions.md`](../architecture/frontend/structure-and-conventions.md#checks-and-tests).

**Browser end-to-end test (optional, later):** one Playwright run of register → verify → login → create workspace → invite and accept, against the local stack, once the core screens settle.
