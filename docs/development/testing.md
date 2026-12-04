- **Status:** draft
- **Last reviewed:** 2026-12-04
- **Owner:** Nebiyu

# Testing Strategy & Conventions

Testing standards for both Lakio's Django backend (`backend/`) and React + Vite SPA (`frontend/`).

## One-Command Verification (Repository Root)

Run everything from `lakio/`:

```powershell
python check.py
```

This runs the 8-gate backend suite, then `npm run check` in `frontend/`, and exits non-zero if either side fails. Use the individual commands below when debugging one side.

## Backend (`pytest` + `backend/scripts/check.py`)

Run the full backend verification suite from `lakio/backend/`:

```powershell
.\.venv\Scripts\python.exe scripts/check.py
```

- **Automated gates:** `manage.py check`, `ruff check .`, `ruff format --check .`, `mypy .`, `lint-imports --cache-dir .cache/import_linter`, `makemigrations --check --dry-run`, `scripts/check_docs.py`, and `pytest -v`.
- **PostgreSQL-backed test suite:** Runs against real PostgreSQL (`config.settings.test`) so functional `Lower()` constraints, partial unique indexes (`uniq_workspace_single_owner`), and `select_for_update()` locking are exercised faithfully.
- **Cross-tenant isolation (`ADR-0005`):** Every tenant-owned model is verified by the bidirectional metaprogramming suite (`backend/tests/test_workspace_scoping.py`), and every endpoint includes `404` cross-workspace and `403` role/disabled-state assertions using the canonical `{code, message, details, request_id}` envelope.
- **Security-sensitive test gates:** Exhaustive coverage for session auth, CSRF enforcement on anonymous unsafe `/auth/*` routes, `WorkspaceInvitation` HMAC token consumption/expiry, ownership transfer locking, `SUSPENDED` recovery allowlists (`ADR-0011`), and OpenAPI schema generation (`drf-spectacular`).
- **API Keys endpoint coverage (`ADR-0013`):** `backend/apps/accounts/tests/test_api_keys.py` covers expiry presets/custom/never, expired-key authentication, `lk_test_` authentication, old-pepper rotation, archived read-only `GET`, `DEVELOPER` revoke denial, denied-attempt audit rows, and the existing create/list/revoke contract.
- **Pending backend test items (Feats 2–4):** AWS SES/SNS mocking (`moto` / `responses`), Celery `on_commit` capture assertions with `CELERY_TASK_ALWAYS_EAGER = False`, and OpenAPI snapshot drift checks in CI.

## Frontend (`Vitest` + React Testing Library + `npm run check`)

Run the full frontend verification suite from `lakio/frontend/`:

```powershell
npm run check
```

- **Automated gates:**
  1. `tsc --noEmit` (`strict: true`)
  2. `eslint .` (React Hooks + cross-module `no-restricted-imports` boundary rules)
  3. `prettier --check .`
  4. `vitest run`
  5. `vite build` (verifies TanStack Router route-tree generation and production bundle)
- **Feature-slice test expectations (`src/modules/<module>/features/<feature>/__tests__/`):**
  - **API & Error Envelope mapping:** Verify `VALIDATION_ERROR.details` maps cleanly to React Hook Form field errors, `429` surfaces `retry_after_seconds`, and `500` shows `request_id`.
  - **RBAC & Workspace Lifecycle gating:** Verify role-restricted navigation and buttons (`OWNER`, `ADMIN`, `DEVELOPER`, `ACCOUNTANT`, `VIEWER`) and verify `SUSPENDED` workspaces keep only the 3 `ADR-0011` recovery writes enabled while `ARCHIVED` disables all writes.
  - **Auth & Multi-tab routing flows:** Verify CSRF bootstrap + retry-once behavior, `/verify-email` / `/reset-password` / `/accept-invite` token flows, `queryClient.clear()` on logout, and member-removal `created-keys` revocation checkboxes.
- **Smoke E2E (Playwright, optional once core screens stabilize):** End-to-end browser test covering `register -> verify -> login -> create workspace -> invite/accept` against the live local Django + Vite stack.
