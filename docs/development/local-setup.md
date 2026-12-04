- **Status:** draft
- **Last reviewed:** 2026-12-04
- **Owner:** Nebiyu

# Local Development Setup & Daily Workflow

Standard rules and commands for running Lakio locally on Windows (host Python/Django via `uv` + Docker Desktop backing services). Both developers and AI agents must follow these conventions.

## Architecture Split (Host + Docker)

- **Django & Celery run on the host** inside `backend/.venv/` (managed by `uv` via [backend/pyproject.toml](../../backend/pyproject.toml) and `backend/uv.lock`).
- **Backing services run in Docker** via [docker-compose.yml](../../docker-compose.yml) with named persistent volumes:
  - **PostgreSQL 16** (`postgres:16-alpine`) on `localhost:5432` -> volume `postgres_data`
  - **Redis 7** (`redis:7-alpine`, AOF enabled) on `localhost:6379` -> volume `redis_data`
  - **MinIO (S3)** (`cgr.dev/chainguard/minio:latest`) on `localhost:9010` (S3 API) and `localhost:9011` (Console) -> volume `minio_data`
- **Why PostgreSQL (never SQLite):** Lakio uses PostgreSQL-only features (`ArrayField`, `GinIndex`, `Lower()` functional unique constraints, partial indexes, and row-level `select_for_update()`).
- **Port isolation:** Ports `5432`, `6379`, `9010`, and `9011` are chosen so they do not collide with the Plunk reference stack (`55432`, `56379`, `9000`/`9001`).
- **MinIO image note:** Official `minio/minio` images were withdrawn from Docker Hub; [docker-compose.yml](../../docker-compose.yml) uses `cgr.dev/chainguard/minio:latest`, which includes `/usr/bin/mc` for `mc ready local` healthchecks.

## One-Time Setup

1. **Prerequisites:** Python `3.12+` (`3.13` locally), `uv`, and **Docker Desktop for Windows** (WSL 2 engine running).
2. **Create `.env` at the repo root (`lakio/`):**
   ```powershell
   Copy-Item .env.example .env
   ```
   Both `docker compose` and [base.py](../../backend/config/settings/base.py) read `lakio/.env`.
3. **Sync backend dependencies:**
   ```powershell
   python -m uv sync --directory backend
   ```

## Daily Start & Stop Workflow

Run Docker commands from the repo root (`lakio/`) and Django commands from `lakio/backend/`:

```powershell
# 1. Ensure Docker Desktop is running, then start PostgreSQL, Redis, and MinIO
docker compose up -d
docker compose ps

# 2. Apply migrations and run Django dev server
Set-Location backend
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

- **Django Admin:** `http://127.0.0.1:8000/admin/`
- **MinIO Console:** `http://localhost:9011` (default credentials in [.env.example](../../.env.example))
- **Optional Celery worker (second terminal in `backend/`):**
  ```powershell
  .\.venv\Scripts\celery.exe -A config worker -l info
  ```
- **When done coding for the day (frees RAM while keeping DB/MinIO data):**
  ```powershell
  docker compose stop
  ```

> **Data Safety Rule:** Never run `docker compose down -v` unless you intentionally want to destroy `postgres_data`, `redis_data`, and `minio_data`. Named volumes persist across `docker compose stop`, `docker compose down` (without `-v`), and Windows reboots.

## Verification & Tool Cache Rules

Run every backend and frontend gate in one command from `lakio/`:

```powershell
python check.py
```

Or run the sides separately:

```powershell
# backend
Set-Location backend
.\.venv\Scripts\python.exe scripts/check.py

# frontend
Set-Location ..\frontend
npm run check
```

The backend suite includes `manage.py check`, Ruff lint/format, Mypy, Import Linter, migration drift, the docs consistency gate (`scripts/check_docs.py`), and `pytest`. Individual steps remain available when debugging:

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\ruff.exe check .
.\.venv\Scripts\ruff.exe format --check .
.\.venv\Scripts\mypy.exe .
.\.venv\Scripts\lint-imports.exe --cache-dir .cache/import_linter
.\.venv\Scripts\python.exe scripts/check_docs.py
.\.venv\Scripts\pytest.exe
```

- **Unified cache folder:** `ruff`, `mypy`, and `pytest` write caches to `backend/.cache/` via [backend/pyproject.toml](../../backend/pyproject.toml); pass `--cache-dir .cache/import_linter` to `lint-imports` so it stays in the same directory.
- **Git hygiene:** Keep `backend/pyproject.toml`, `backend/uv.lock`, `.env.example`, and `docker-compose.yml` tracked; never commit `.env`, `backend/.venv/`, `backend/.cache/`, `__pycache__/`, or Docker volume data.

## Frontend Workflow (`frontend/` — React + Vite + `npm`)

- **Prerequisites:** Node.js `20+` (`npm` included).
- **Install & Run Dev Server (`http://localhost:3000`, matching `FRONTEND_URL`):**
  ```powershell
  Set-Location frontend
  npm install
  npm run dev
  ```
  Vite proxies `/api/*` requests to Django at `http://127.0.0.1:8000` so `SameSite=Lax` session cookies and `csrftoken` work on one origin without CORS ([ADR-0012](../architecture/decisions/0012-frontend-stack-and-structure.md)).
- **Regenerate OpenAPI Types (after any DRF serializer or URL change):**
  ```powershell
  # backend/: write JSON (the --format flag keeps the .json extension valid)
  .\.venv\Scripts\python.exe manage.py spectacular --file ..\frontend\openapi\schema.json --format openapi-json

  # frontend/: regenerate TypeScript types from the checked-in schema
  npm run openapi:gen:file
  ```
  `npm run openapi:gen` against `http://127.0.0.1:8000/api/schema/` also works while the dev server is running.
- **Run All Frontend Checks:**
  ```powershell
  npm run check
  ```
  Runs `tsc --noEmit`, `eslint .`, `prettier --check .`, `vitest run`, and `vite build`.

## Remaining Open Items (Later Feats)

- **AWS SES sandbox setup:** Verified sender domain/address checklist for manual SES testing (Feat 2/3 `mail`).
- **Env configuration validation:** Decide whether production settings should enforce stricter schema checks beyond `django-environ` missing-key failures.
- **Production reverse-proxy config:** Add Nginx/Caddy config routing `/api/*` + `/admin/*` to Django and `/*` to static `frontend/dist/` under [`../architecture/infrastructure/README.md`](../architecture/infrastructure/README.md).
