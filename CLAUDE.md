- **Status:** accepted
- **Last reviewed:** 2026-12-06
- **Owner:** Nebiyu

# Lakio: Working Agreement for Claude

Claude Code loads this file at the start of every session. It applies to every AI agent working in this repository. Lakio is a multi-tenant email platform on Amazon SES for Ethiopian developers, priced in birr: a Django backend (`backend/`) and a React dashboard (`frontend/`).

## 1. Start of every session

1. Open [`PLAN.md`](PLAN.md), then the current milestone file in [`docs/roadmap/`](docs/roadmap/README.md). Pick the next unticked checklist item unless the owner asks for something else.
2. Load only the docs that item links to. [`docs/README.md`](docs/README.md) says which folder answers which question; each feature file in [`docs/features/`](docs/features/) links to its own code.
3. Follow the full [session routine](docs/roadmap/README.md#how-a-working-session-runs). At the end, tick the checklist and update the [question and risk registers](docs/product/open-questions-and-risks.md).

## 2. Working with the owner

- **Plain language.** The owner does not read code. Explain what changed and why in everyday words, and teach concepts without code.
- **Decisions are the owner's.** Ask with multiple-choice options that show the industry standard and your recommendation, recommended option first.
- **Work in batches and stop for review.** Present a short file-level plan before large edits, get a yes, do one batch, then report. Never produce unreviewed multi-file dumps.
- **Research by tier** ([register](docs/product/open-questions-and-risks.md)):
  - **Hard** (money, security, tenancy, delivery correctness): how Plunk solves it (with file evidence), the industry standard, Lakio's options, and a recommendation. Record the decision in an ADR.
  - **Easy** (reversible, low risk): options and a recommendation in one short entry; no ADR.
- **One feature per session,** with fresh context and its docs attached.
- **Evidence over memory.** Cite exact file paths and line numbers for every claim about Plunk or Lakio code. Mark guesses as guesses.
- **Say what kind of task it is** before starting: read-only (research or audit, no file writes) or implementation (scoped edits).

## 3. Never

These hold even when a request seems to ask for them. Stop and say so instead.

1. **Never commit, push, or create branches.** Only the owner runs git. When work is ready, hand over batches: one `git add` and one `git commit -m "<subject>" -m "<body>"` per batch, in PowerShell blocks, ordered so each commit builds, written to the rules in [`CONTRIBUTING.md`](CONTRIBUTING.md#commits-and-workflow). Tell the owner to run them from the repository root (`lakio/`).
2. **Never paste Plunk source** (code, CSS, class lists, assets). Plunk is AGPL-3.0. Mirror its look and behavior with our own code ([ADR-0015](docs/architecture/decisions/0015-dashboard-mirrors-plunk-with-own-code.md)).
3. **Never relax tests.** Do not delete, skip, or loosen an assertion to make a suite pass.
4. **Never switch the database to SQLite,** and never run `docker compose down -v` (it wipes the data volumes).
5. **Never commit secrets:** `.env`, `backend/.venv/`, `backend/.cache/`.
6. **Never edit research snapshots** under [`docs/research/`](docs/research/plunk/README.md) outside an explicit new research task.
7. **Never rewrite an accepted ADR's body.** Add a new ADR, or a dated banner pointing to one ([rules](docs/architecture/decisions/README.md)).
8. **Never create apps, folders, or new top-level structure** outside [the backend layout](docs/architecture/backend/application-structure.md) or [the frontend layout](docs/architecture/frontend/structure-and-conventions.md) without the owner's yes.

## 4. Commands

Run everything from the repository root unless noted. This is Windows; the shell may be PowerShell or Git Bash.

| What | Command |
| :--- | :--- |
| Every check (backend gates, docs check, frontend) | `python check.py` |
| Backend checks only | `cd backend; uv run python scripts/check.py` |
| Docs check only | `cd backend; uv run python scripts/check_docs.py` |
| Backend tests | `cd backend; uv run pytest -q` |
| Frontend checks (types, lint, format, tests, build) | `cd frontend; npm run check` |
| Regenerate the frontend API types after an API change | `cd frontend; npm run openapi:gen` (Django must be running) |
| Local services | `docker compose up -d` (Postgres `5432`, Redis `6379`, MinIO `9010`/`9011`, Mailpit `1025`/`8025`) |
| Django | `http://127.0.0.1:8000` (admin at `/admin/`); preview config `django` |
| Dashboard | `http://localhost:3000`, forwards `/api` to Django; preview config `dashboard` |
| Local inbox (customer mail while `MAIL_TRANSPORT=mailpit`) | `http://localhost:8025` |

Setup details: [`docs/development/local-setup.md`](docs/development/local-setup.md).

**Gotchas**

- Python writes CRLF line endings on Windows and Prettier then fails the frontend check. Write files with `newline=''`, or run `npx prettier --write <file>` from `frontend/`.
- The Plunk reference clone is at `../plunk` (commit `7e18c17`). Read it; never copy from it.
- `check.py` must pass before handing over commit batches.

## 5. Architecture rules (non-negotiable)

Every design and every feature upholds these nine rules:

1. **Tenant isolation:** every tenant-owned query is scoped to a `Workspace`, including admin views and background Celery tasks.
2. **Two auth planes:** the dashboard uses server-side Django sessions; the API uses hashed, scoped API keys (`lk_live_...` / `lk_test_...`). Never mix them or show secret keys to members without permission.
3. **Idempotency:** sends and state-changing retries use a durable, database-backed idempotency record, so duplicates never double-send or double-charge.
4. **Status machine:** messages move `queued -> sending -> sent -> delivered/bounced/complained`, plus `scheduled`/`cancelled`, and stale or out-of-order updates are rejected.
5. **Per-tenant suppression:** bounces and complaints are kept per workspace and permanently block marketing sends, never leaking across workspaces.
6. **Quota accounting:** reserve quota when a message is queued, commit only when SES accepts it, release on failure or cancellation.
7. **Cancellation is a state change:** cancelling a scheduled or running campaign is a guarded transition, never a delete of sent history.
8. **Webhook and SSRF defense:** incoming provider webhooks need signature checks and replay limits; outgoing webhooks are protected against SSRF and DNS rebinding.
9. **Abuse control:** onboarding vetting, per-tenant rate limits, content checks, and the ability to pause a workspace at once, to protect the shared SES reputation.

Also:

- **Decisions live in ADRs.** Any cross-cutting change needs a new ADR in [`docs/architecture/decisions/`](docs/architecture/decisions/README.md).
- **API keys:** [ADR-0013](docs/architecture/decisions/0013-api-key-lifecycle-scope-and-expiry.md) owns expiry, scopes, revoke rights, denied-attempt auditing, and live-key creation. Change it and the API Keys feature doc together.
- **Testing:** always write and run tests for authentication, authorization, tenancy, webhook, and billing changes.
- **Security:** review [`docs/development/security-guidelines.md`](docs/development/security-guidelines.md) on every auth, tenancy, mail, webhook, billing, or SMTP feature. When v1 is finished, remind the owner in plain words to run the full security audit before v2 starts.

## 6. Docs rules

- **One fact, one home** ([ADR-0014](docs/architecture/decisions/0014-documentation-structure.md)). Put each rule, decision, or status in the one file that owns it and link to it elsewhere. Progress lives only in the current milestone's checklist and the "Current milestone" line of `PLAN.md`. Never repeat counts such as endpoints or tests.
- **One file per feature,** `docs/features/<app>/<feature>.md`, from the [template](docs/features/_template.md): contract, decisions, tests that prove it, and where its code is, with example JSON and no code. Write it when the feature's milestone starts and keep it matching what was built. Shared ideas are explained once in [`docs/development/concepts.md`](docs/development/concepts.md).
- **Update docs with the change.** A change in behavior updates the affected docs in the same batch, bumps `Last reviewed`, and keeps the `Implementation` header true. The docs check fails on bad headers and broken links, and warns past the [size limits](docs/README.md#size-limits).
- **Market and Plunk research** is background, not decisions: [`docs/research/market/`](docs/research/market/README.md) and [`docs/research/plunk/`](docs/research/plunk/README.md).

## 7. Where to look

- Plan and current milestone: [`PLAN.md`](PLAN.md)
- Which folder answers which question: [`docs/README.md`](docs/README.md)
- Decisions: [`docs/architecture/decisions/README.md`](docs/architecture/decisions/README.md)
- Code, naming, and test standards: [`docs/development/standards-and-testing.md`](docs/development/standards-and-testing.md)
- Dashboard screens to mirror: [`docs/architecture/frontend/plunk-screen-map.md`](docs/architecture/frontend/plunk-screen-map.md)
- Commit rules: [`CONTRIBUTING.md`](CONTRIBUTING.md#commits-and-workflow)
