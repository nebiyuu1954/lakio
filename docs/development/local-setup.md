- **Status:** accepted
- **Last reviewed:** 2026-12-08
- **Owner:** Nebiyu

# Local Setup and Commands

How to run Lakio on Windows, and the **only** place that lists the commands. Coding and test rules are in [`standards-and-testing.md`](standards-and-testing.md).

## How it is split

- **Django and Celery run on your machine** in `backend/.venv/`, managed by `uv` ([`backend/pyproject.toml`](../../backend/pyproject.toml), `backend/uv.lock`).
- **Supporting services run in Docker** ([`docker-compose.yml`](../../docker-compose.yml)), each keeping its data in a named volume:

| Service | Address | Volume |
| :--- | :--- | :--- |
| PostgreSQL 16 | `localhost:5432` | `postgres_data` |
| Redis 7 (saves to disk, never drops jobs) | `localhost:6379` | `redis_data` |
| MinIO (S3-compatible storage) | `localhost:9010` (API), `localhost:9011` (console) | `minio_data` |
| Mailpit (local catch-all inbox) | `localhost:1025` (SMTP), `http://localhost:8025` (inbox) | none: mail is kept only while it runs |

- **Mail goes to Mailpit locally.** The `MAIL_TRANSPORT` setting chooses where Lakio sends customer email: `mailpit` (the default on your machine) or `ses` (Amazon). Tests always use `ses` against a fake Amazon (`moto`), and production refuses to start with `mailpit`.

- **Always PostgreSQL, never SQLite:** Lakio relies on PostgreSQL-only features (array fields, case-insensitive unique rules, partial indexes, row locking).
- These ports do not clash with the Plunk reference stack (`55432`, `56379`, `9000`/`9001`).
- MinIO uses the `cgr.dev/chainguard/minio` image because the official one was withdrawn from Docker Hub.

## One-time setup

1. Install Python 3.12+ (3.13 locally), `uv`, Node.js 20+, and Docker Desktop (WSL 2 engine).
2. In the repo root (`lakio/`), create `.env`; both Docker and Django read it:
   ```powershell
   Copy-Item .env.example .env
   ```
3. Install backend packages:
   ```powershell
   python -m uv sync --directory backend
   ```
4. Install frontend packages, in `frontend/`:
   ```powershell
   npm install
   ```

## Daily start and stop

From `lakio/`, start the services and check they are healthy:

```powershell
docker compose up -d
docker compose ps
```

From `lakio/backend/`, apply database changes and start Django:

```powershell
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

From `lakio/frontend/`, start the dashboard at `http://localhost:3000`; it forwards `/api/*` to Django so cookies work on one address ([ADR-0012](../architecture/decisions/0012-frontend-stack-and-structure.md)):

```powershell
npm run dev
```

Background worker, in a second terminal in `backend/`. It sends the emails the API accepts, so without it they stay `queued`. It listens on all three queues; `-P solo` is needed on Windows:

```powershell
.\.venv\Scripts\celery.exe -A config worker -l info -P solo -Q send,feedback,maintenance
```

Scheduler, in a third terminal in `backend/`, only when you need timed jobs (today: the 10-minute check of pending domains). Locally a domain verifies at once when you press "verify", so you can usually skip it:

```powershell
.\.venv\Scripts\celery.exe -A config beat -l info
```

- Django Admin: `http://127.0.0.1:8000/admin/`. MinIO console: `http://localhost:9011` (login in [`.env.example`](../../.env.example)). Mailpit inbox: `http://localhost:8025`.
- When done for the day, free memory and keep all data:
  ```powershell
  docker compose stop
  ```

> **Never run `docker compose down -v`**: it deletes the database, Redis, and MinIO data. Data survives `stop`, `down` without `-v`, and reboots.

## Checks

Every check, backend and frontend, in one command from `lakio/`:

```powershell
python check.py
```

Backend only, from `backend/`:

```powershell
.\.venv\Scripts\python.exe scripts/check.py
```

It runs these eight steps, which you can also run one at a time when debugging:

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\ruff.exe check .
.\.venv\Scripts\ruff.exe format --check .
.\.venv\Scripts\mypy.exe .
.\.venv\Scripts\lint-imports.exe --cache-dir .cache/import_linter
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
.\.venv\Scripts\python.exe scripts/check_docs.py
.\.venv\Scripts\pytest.exe
```

Frontend only, from `frontend/` (type check, lint, formatting, tests, production build):

```powershell
npm run check
```

## Regenerating API types

After any backend API change, refresh the dashboard's TypeScript types. With Django running, from `frontend/`:

```powershell
npm run openapi:gen
```

Or without Django running, write the schema from `backend/`, then generate from `frontend/`:

```powershell
.\.venv\Scripts\python.exe manage.py spectacular --file ..\frontend\openapi\schema.json --format openapi-json
```

```powershell
npm run openapi:gen:file
```

## Files and caches

- `ruff`, `mypy`, and `pytest` write their caches to `backend/.cache/`; `lint-imports` is pointed there with `--cache-dir`.
- Commit `backend/pyproject.toml`, `backend/uv.lock`, `.env.example`, and `docker-compose.yml`. Never commit `.env`, `backend/.venv/`, `backend/.cache/`, `__pycache__/`, or Docker volume data.
