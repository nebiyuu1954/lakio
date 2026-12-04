- **Status:** accepted
- **Last reviewed:** 2026-12-04
- **Owner:** Nebiyu
- **Implementation:** partial

# Backend Application Structure

Per [ADR-0001](../decisions/0001-modular-monolith.md), the P0 Django backend is structured as a three-app modular monolith (`accounts`, `mail`, `billing`) in a single PostgreSQL schema. `mail` stays strictly a pure **Delivery Core** in P0 so future P1/P2 apps (`marketing`, `workflows`) can be added cleanly alongside it without bloating delivery code.

## Top-Level Repository Layout

```text
project/
├── backend/                  # Django modular monolith
│   ├── config/               # Django settings (base/local/prod), root urls.py, celery.py, wsgi/asgi
│   ├── core/                 # Shared technical primitives (no business logic):
│   │                         # WorkspaceScopedMixin, WorkspaceScopedModel, DRF exception handler,
│   │                         # RequestID middleware, pagination (planned /health, /config)
│   ├── apps/
│   │   ├── accounts/         # Auth, Workspaces, Invitations, RBAC, API Keys, Audit
│   │   ├── mail/             # Pure Delivery Core (Domains, Messages, SES/SNS, Suppressions, Webhooks, Logs)
│   │   └── billing/          # ETB Wallet, Manual CBE/Telebirr Receipts, VAT, Quota
│   ├── tests/                # Shared pytest conftest + metaprogramming WorkspaceScopedMixin tests
│   ├── manage.py
│   └── pyproject.toml        # Dependencies + ruff, mypy, pytest, import-linter config
├── frontend/                 # React 19 + Vite + TypeScript SPA (see docs/architecture/frontend/)
├── deploy/                   # Compose/sidecar configs (Postgres, Redis, MinIO, SMTP)
└── docs/                     # Architecture, research, and development docs
```

## Inside Each App (Hybrid Core + Feats)

To prevent Plunk-style 1,000+ line `views.py` and `services.py` monoliths while keeping Django migrations and model discovery native, each app uses **shared Django entrypoints at the app root** and **vertical feats under `features/`**:

```text
backend/apps/<app>/
├── apps.py
├── models/                  # Shared app tables (Django discovers via models/__init__.py)
├── migrations/              # Standard Django migrations
├── admin.py                 # Locked-down Django admin registrations
├── permissions.py           # Shared app DRF permission classes
├── facade.py                # ONLY public Python interface exposed to sibling apps
├── urls.py                  # Composes features/*/urls.py
├── features/                # Vertical feats (views, serializers, services, selectors, tasks as needed)
│   └── <feature_name>/
└── tests/                   # Mirrors features/ plus cross-tenant isolation tests
```

- **Example (`accounts`):** `models/` (`user.py`, `workspace.py`, `invitation.py`, `api_key.py`, `audit.py`) + `features/` (`auth/`, `workspaces/`, `invitations/`, `api_keys/`, `audit/`).
- **Example (`mail`):** `models/` (`domain.py`, `message.py`, `event.py`, `suppression.py`, `webhook.py`, `idempotency.py`, `api_request.py`) + `features/` (`sending/`, `domains/`, `sns_feedback/`, `suppressions/`, `outbound_webhooks/`, `logs/`).
- **Keep features lean:** Only create files a feature actually uses (for instance, `audit/` does not need an empty `tasks.py`).

## Cross-App Boundary & `import-linter` Rule

- **Facade contract:** When `mail` or `billing` needs auth verification, workspace status/pause checks, `for_workspace()`, or role checking, it calls `accounts/facade.py` (for example `verify_api_key()`, `for_workspace()`, `check_role()`). When `accounts` or `mail` interacts with quota or sending, it calls `billing/facade.py` or `mail/facade.py`. Cross-app facade functions exchange **frozen dataclasses** or primitive DTOs rather than leaking Django ORM model instances.
- **Automated enforcement (`import-linter`):** CI runs `import-linter` contracts forbidding any app (`accounts`, `mail`, `billing`) from importing another app's `models/`, `features/`, or internal helpers—allowing cross-app imports strictly through `<app>/facade.py`. *(Django ForeignKeys across apps use string model references such as `'accounts.Workspace'` inside `models/`, keeping runtime coupling strictly at the database schema level.)*
