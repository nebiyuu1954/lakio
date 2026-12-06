- **Status:** accepted
- **Last reviewed:** 2026-12-06
- **Owner:** Nebiyu
- **Implementation:** partial

# Backend Application Structure

Per [ADR-0001](../decisions/0001-modular-monolith.md), the backend is one Django project split into three apps that share one PostgreSQL database: `accounts`, `mail`, and `billing`. In v1, `mail` is only the **delivery core** (send, track, suppress). Later apps, such as `marketing` for v2 campaigns and `workflows` for v3 automation ([versions](../../product/versions.md)), sit next to it instead of growing it.

## Repository layout

```text
lakio/
├── backend/                  # Django project
│   ├── config/               # Settings (base, local, test, prod), root urls.py, celery.py, wsgi/asgi
│   ├── core/                 # Shared technical building blocks, no business rules: workspace
│   │                         # scoping, request id, error format, pagination, key hashing
│   ├── apps/
│   │   ├── accounts/         # Auth, workspaces, invitations, roles, API keys, audit (built in M0)
│   │   ├── mail/             # Delivery core: domains, sending, SES/SNS feedback, suppressions,
│   │   │                     # outbound webhooks, logs (folders only; built from M1)
│   │   └── billing/          # Birr wallet, CBE/Telebirr receipts, VAT, quota (empty until M4)
│   ├── tests/                # Project-wide tests (core building blocks, workspace scoping, API docs)
│   ├── scripts/              # check.py (all backend gates) and check_docs.py
│   └── pyproject.toml        # Dependencies plus ruff, mypy, pytest, and import-linter settings
├── frontend/                 # React dashboard (see ../frontend/structure-and-conventions.md)
├── docs/                     # This documentation
├── docker-compose.yml        # Local Postgres, Redis, MinIO
└── check.py                  # Runs every backend and frontend check
```

## Inside each app

Shared Django pieces stay at the app root, and each feature gets its own folder under `features/`. This keeps any one file from growing into the 1,000-line `views.py` or `services.py` files Plunk has, while Django still finds models and migrations the normal way.

```text
backend/apps/<app>/
├── apps.py
├── models/                  # The app's tables, one file per model, listed in models/__init__.py
├── migrations/
├── admin.py                 # Locked-down Django admin
├── permissions.py           # Role checks shared by the app's features
├── facade.py                # The only code other apps may import
├── urls.py                  # Joins every features/<name>/urls.py
├── features/
│   └── <feature_name>/      # views, serializers, services, selectors, tasks: only the ones it uses
└── tests/                   # One test file per feature, plus cross-workspace isolation tests
```

- **`accounts` today:** `models/` holds `user.py`, `workspace.py`, `invitation.py`, `api_key.py`, and `audit.py`; `features/` holds `auth/`, `workspaces/`, `invitations/`, `api_keys/`, and `audit/`. Each feature file in [`docs/features/`](../../features/) links to its exact folders.
- **`mail` (planned):** models for domains, messages, events, suppressions, webhooks, idempotency keys, and API request logs; features `sending/`, `domains/`, `sns_feedback/`, `suppressions/`, `outbound_webhooks/`, and `logs/` (the folders exist and are empty).
- **Keep features lean:** create only the files a feature uses. For example, `audit/` has no `tasks.py`.

## How apps talk to each other

- **Through the facade only.** When one app needs something from another, it calls that app's `facade.py`. The functions take and return small frozen data objects or plain values, never Django model objects. Today `accounts/facade.py` offers `get_workspace_context()`, which returns a user's role and the workspace status. `mail` and `billing` will add functions such as API key checks and quota reservation as they are built.
- **Checked automatically.** `import-linter` (configured in `backend/pyproject.toml`, run by `backend/scripts/check.py`) fails the check if any app imports another app's models, features, or helpers instead of its `facade.py`, or if `core` imports any app. Links between tables in different apps use string references such as `'accounts.Workspace'`, so the apps are tied together only in the database.
