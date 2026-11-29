- **Status:** planned
- **Last reviewed:** 2026-11-27
- **Owner:** unassigned

> **Placeholder (`[PLACEHOLDER]`):** Testing conventions and harnesses are planned outlines pending Django project scaffolding and the first `accounts` vertical slice.

# Testing Strategy & Conventions

## Planned Contents

- **`pytest` + `factory_boy` suite layout:** Per-app test discovery (`<app>/tests/`), shared fixtures in `conftest.py`, and database transaction rules.
- **AWS SES & SNS mocking in CI:** Using `moto` and `responses` to verify MIME calls, configuration sets, and webhook verification without hitting live AWS.
- **Cross-tenant isolation test template:** Mandatory parameterized test mixins enforcing cross-workspace `403`/`404` across every DRF view and Celery task.
- **Security-sensitive test gates:** Exhaustive coverage expectations for auth sessions, CSRF, `ApiKey` hashing/revocation/scopes, disabled workspaces, quota transactions, and signed webhooks.
- **CI checks:** Commands run on every PR (`pytest`, `ruff check`, `mypy`, `import-linter`, `makemigrations --check`, `spectacular --validate`).

## Open Questions

1. **Test database & speed target:** Should CI run tests against real PostgreSQL (matching `LOWER(email)` functional constraints and `select_for_update`) rather than SQLite? *(Rationale: SQLite lacks Postgres JSON indexing, partial unique indexes, and real row locking used across multi-tenant/quota code.)*
2. **Celery `on_commit` testing strategy:** Will tests execute with `CELERY_TASK_ALWAYS_EAGER = False` + `django_capture_on_commit_callbacks` by default, calling task functions explicitly in unit tests? *(Rationale: Eager mode hides pre-commit race bugs and retry error handling.)*
3. **Cross-tenant test enforcement:** Should we provide a reusable base test class or pytest fixture parametrized by role (`Admin`, `Developer`, `Accountant`, `Viewer`) and scope (`full_access`, `sending_access`)? *(Rationale: Making cross-tenant checks effortless increases the odds every new endpoint gets tested thoroughly.)*
4. **Integration smoke tests vs. SES sandbox:** Which manual/staging integration tests run against the real AWS SES mailbox simulator addresses instead of `moto`? *(Rationale: `moto` validates `boto3` parameters, whereas SES simulator addresses verify live credentials, DNS DKIM, and SNS topic signatures.)*
5. **OpenAPI schema regression check:** Should CI fail if code changes alter the generated `drf-spectacular` YAML without a committed schema snapshot update? *(Rationale: Enforcing schema snapshots catches accidental breaking API changes before SDK or frontend regressions occur.)*

This document will be promoted to `draft` when: the `accounts` baseline models and first cross-tenant isolation test suite are implemented.
