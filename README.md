- **Status:** accepted
- **Last reviewed:** 2026-11-29
- **Owner:** unassigned

# Lakio

> **Email delivery, made simple.** Email infrastructure for developers and businesses.

A multi-tenant transactional (and future marketing) email infrastructure platform modeled as a modular monolith in Django, designed to manage workspaces, sender domains, message delivery via Amazon SES, and prepaid ETB workspace billing.

- **Brand / Package / Repo:** `Lakio` (`lakio`)
- **Django Project / Apps:** `config` (`accounts`, `mail`, `billing`)
- **Target Stack:** Django 5.x, Django REST Framework, PostgreSQL (single schema), Celery + Redis, Amazon SES, S3/MinIO, `pytest` + `factory_boy`, Sentry, and OpenAPI via `drf-spectacular`.

## Documentation

- Start with the [Project Plan & Roadmap](PLAN.md) to see our current phase and next steps.
- Use the [Documentation Index](docs/README.md) as the master directory for all architecture, research, product, and decision records.
- Development environment notes live in [Local Setup](docs/development/local-setup.md).
