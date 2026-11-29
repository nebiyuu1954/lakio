- **Status:** planned
- **Last reviewed:** 2026-11-27
- **Owner:** unassigned

> **Placeholder (`[PLACEHOLDER]`):** Local development tooling is not created yet; no Django project exists in this repository during the design phase.

# Local Development Setup

## Planned Contents

- **Backing infrastructure Compose file:** Local PostgreSQL, Redis, and MinIO services (isolated from any host Node/Plunk test containers).
- **Environment variable matrix:** Required secrets and settings (`DATABASE_URL`, `REDIS_URL`, `DJANGO_SECRET_KEY`, `SERVER_PEPPER`, `AWS_SES_*`, `S3_*`, `SENTRY_DSN`).
- **Python virtualenv & dependencies:** Supported Python version, lockfile/installer workflow (`uv` / `pip`), and pre-commit hooks.
- **Process startup commands:** Django dev server (`runserver`), Celery worker + Celery Beat, and MinIO bucket bootstrap.
- **AWS SES sandbox setup:** Verified sender domain/address checklist for manual sandbox testing.
- **Test & lint commands:** Running `pytest`, `ruff`, `mypy`, `import-linter`, and OpenAPI schema checks.

## Open Questions

1. **Python packaging & lockfile tool:** Will the repo standardize on `uv` (`pyproject.toml` + `uv.lock`), Poetry, or `pip-tools`? *(Rationale: Locking package tooling prevents mismatched virtualenvs between contributors and CI.)*
2. **Local Docker port offsets:** Which host ports will local Postgres, Redis, and MinIO bind to so they never collide with any concurrently running reference stack or other local service? *(Rationale: Running the Plunk reference stack and our Django stack concurrently during migration research will fail if ports conflict.)*
3. **Local SES / email capture mode:** Should local dev default to Django's console/Mailpit SMTP backend for quick iteration and opt into real AWS SES sandbox credentials via `.env`? *(Rationale: Offline or rapid UI testing shouldn't hit AWS quotas unless explicitly testing SES delivery.)*
4. **Env configuration validation:** Should we enforce strict startup validation with `django-environ` or `pydantic-settings` so missing peppers or URLs fail fast on boot? *(Rationale: Silent defaults on security secrets like `SERVER_PEPPER` risk insecure local or staging deployments.)*
5. **Local reverse proxy setup:** Do we need a local Caddy/Nginx config to test `app.localhost` and `api.localhost` same-site cookies and CSRF behavior locally? *(Rationale: Testing cookies across pure `localhost:3000` vs `localhost:8000` hides cross-subdomain cookie edge cases until production.)*

This document will be promoted to `draft` when: the Django project skeleton (`accounts`, `mail`, `billing` + Compose dev file) is scaffolded.
