- **Status:** accepted
- **Last reviewed:** 2026-12-14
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
│   │                         # scoping, request id, error format, pagination, key hashing,
│   │                         # request size caps, private file storage
│   ├── apps/
│   │   ├── accounts/         # Auth, workspaces, invitations, roles, API keys, audit (built in M0)
│   │   ├── mail/             # Delivery core: domains, sending, SES/SNS feedback, suppressions,
│   │   │                     # outbound webhooks, logs (being built in M1)
│   │   └── billing/          # Birr wallet, CBE/Telebirr receipts, VAT, quota (empty until M4)
│   ├── tests/                # Project-wide tests (core building blocks, workspace scoping, API docs)
│   ├── scripts/              # check.py (all backend gates) and check_docs.py
│   └── pyproject.toml        # Dependencies plus ruff, mypy, pytest, and import-linter settings
├── frontend/                 # React dashboard (see ../frontend/structure-and-conventions.md)
├── docs/                     # This documentation
├── docker-compose.yml        # Local Postgres, Redis, MinIO, Mailpit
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
- **`mail` (being built in M1):** `models/` holds `message.py`, `attachment.py`, `domain.py`, `idempotency_key.py`, `ses_report.py`, `message_event.py`, and `suppression.py`; webhooks and API request logs follow. `features/sending/` holds the `/v1` API key check, the `/v1/emails` endpoints with their `Idempotency-Key` handling, and the delivery worker; `features/domains/` holds the Domains endpoints, rules, SES calls, and jobs; `features/sns_feedback/` holds Amazon's report endpoint, its checks, and the `feedback` job; `features/suppressions/` holds the suppression list's rules and dashboard endpoints; `features/logs/` holds the read-only Logs endpoints; `features/sweeps/` holds the timed maintenance jobs; `outbound_webhooks/` is still empty. `mail/urls.py` keeps dashboard routes (`/api/`), developer API routes (`/v1/`), and provider webhooks (`/webhooks/`) apart.
- **Keep features lean:** create only the files a feature uses. For example, `audit/` has no `tasks.py`.

## How apps talk to each other

- **Through the facade only.** When one app needs something from another, it calls that app's `facade.py`. The functions take and return small frozen data objects or plain values, never Django model objects. Today `accounts/facade.py` offers `get_workspace_context()`, which returns a user's role and the workspace status, `authenticate_api_key()`, which turns a `/v1` request's key into a small read-only record of its key, scopes, and workspace state, and `get_workspace_state()`, which background jobs call right before acting, plus `record_workspace_audit_event()`, the `WorkspaceRole` names, and the dashboard permission checks (`IsWorkspaceMember`, `HasWorkspaceRole`) that sibling apps' session-plane views use. `billing/facade.py` offers the quota calls (reserve, commit, release), stubs that allow everything until M4.
- **Checked automatically.** `import-linter` (configured in `backend/pyproject.toml`, run by `backend/scripts/check.py`) fails the check if any app imports another app's models, features, or helpers instead of its `facade.py`, or if `core` imports any app. Links between tables in different apps use string references such as `'accounts.Workspace'`, so the apps are tied together only in the database.
