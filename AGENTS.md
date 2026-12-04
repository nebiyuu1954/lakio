- **Status:** accepted
- **Last reviewed:** 2026-12-04
- **Owner:** Nebiyu

# Agent Working Agreement (`AGENTS.md`)

Rules in this file apply to every AI coding agent working in this repository.

## 1. Workflow & Session Discipline

1. **Declare task mode before starting:** Explicitly state whether the task is **READ-ONLY** (research/audit, zero file writes) or **IMPLEMENTATION** (scoped edits/writes).
2. **Plan first, implement second:** Present a concise file-level plan and get confirmation before large edits. Never produce unreviewed multi-file dumps. For every `User Review Required` point and `Open Question` presenting implementation options, first research and explain concisely and precisely (a) how Plunk solves it (with source evidence) and (b) how the industry / tech standard solves it, before listing Lakio's options and recommended choice.
3. **One feat per session:** Keep each session scoped to a single vertical feat with fresh context and relevant documentation attached.
4. **Evidence over memory:** Cite exact file paths and line numbers for every research claim about Plunk or existing source code. Mark inferences separately from verified code behavior.
5. **Research snapshots are read-only:** Never modify files under [`docs/research/plunk/`](docs/research/plunk/README.md) outside an explicit new Plunk research task.
6. **Testing discipline:** Always write and run tests for authentication, authorization, tenancy, webhook, and billing changes. Never delete, skip, or relax test assertions to make a suite pass.
7. **ADR governance:** Any cross-cutting architectural change requires a new Architecture Decision Record under [`docs/architecture/decisions/`](docs/architecture/decisions/README.md), which is the single source of truth for architectural decisions.
8. **Folder-structure fidelity:** Follow [`docs/architecture/backend/application-structure.md`](docs/architecture/backend/application-structure.md) strictly. Do not create new apps, files, or folders outside that layout without proposing the improvement and getting human confirmation first.
9. **Local environment & Docker hygiene:** Follow [`docs/development/local-setup.md`](docs/development/local-setup.md) for local tooling (`uv` + `backend/.venv`), unified caches (`backend/.cache/`), and Docker Compose (`postgres` `5432`, `redis` `6379`, `minio` `9010`/`9011`). Never switch project settings/migrations from PostgreSQL to SQLite, never run `docker compose down -v` (which wipes persistent volumes), and never commit `.env`, `.venv/`, or `.cache/`.
10. **Per-feature documentation:** Every implemented feature or vertical feat must create or update `docs/features/<app>/<feature>/overview.md` (what it does, architectural decisions, and rejected alternatives) and `docs/features/<app>/<feature>/request-response.md` (concrete JSON request/response scenarios, tagging any pending endpoints if the feat is schema-only), and update [`docs/README.md`](docs/README.md).
11. **Security review & v1 exit audit:** Review [`docs/development/security-guidelines.md`](docs/development/security-guidelines.md) on every auth, tenancy, mail, webhook, billing, or SMTP feat. When finishing v1 (`P0`), remind the user in plain text to run a full security audit before starting v2 (`P1`).

## 2. Non-Negotiable Architectural Constraints

Every design spec and implementation feat must uphold these nine rules:

1. **Tenant isolation:** Every tenant-owned query is scoped to a `Workspace` (including admin views and background Celery tasks).
2. **Two auth planes:** Dashboard traffic uses server-side Django sessions; programmatic API traffic uses hashed, scoped API keys (`lk_live_...` / `lk_test_...`). Never mix or leak secret keys to non-privileged members.
3. **Idempotency:** Send requests and state-changing retries use durable database-backed idempotency guarantees so duplicate calls never double-send or double-charge.
4. **Status machine:** Message states follow strict lifecycle ordering (`queued -> sending -> sent -> delivered/bounced/complained`, plus `scheduled`/`cancelled`), rejecting stale or out-of-order regressions.
5. **Per-tenant suppression:** Bounces and complaints are isolated per workspace and permanently block marketing sends without silently un-suppressing across workspaces.
6. **Quota accounting:** Reserve quota/credits at enqueue time, commit only when SES accepts the message, and release on failure or cancellation.
7. **Cancellation as state transition:** Cancelling a scheduled or in-flight campaign is a guarded state transition, never a hard delete of sent history.
8. **Webhook and SSRF defense:** Inbound/provider webhooks require cryptographic signature verification and replay bounds; outbound workflow webhooks must protect against SSRF and DNS rebinding.
9. **Abuse control:** Enforce onboarding vetting, per-tenant rate limits, content safety checks, and immediate workspace pause capabilities to protect shared SES reputation.

## 3. API Keys & Documentation Freshness

1. **API key lifecycle:** [ADR-0013](docs/architecture/decisions/0013-api-key-lifecycle-scope-and-expiry.md) is the source of truth for archived reads, expiry, scopes, revoke authority, denied-attempt auditing, and live-key creation. Do not change those rules without updating the ADR and the API Keys feature docs.
2. **Doc freshness:** Behavior-changing PRs must update the affected docs in the same PR, bump `Last reviewed`, and keep the architecture doc's `Implementation: implemented | partial | design` banner accurate. `backend/scripts/check_docs.py` is the 8th gate in `backend/scripts/check.py`; the root `python check.py` runs all backend gates plus `frontend/npm run check`.

## 4. References

- Project plan & current phase: [`PLAN.md`](PLAN.md) (check here and [`docs/README.md`](docs/README.md) at the start of every session)
- Master directory & task-to-doc routing table: [`docs/README.md`](docs/README.md) (check here first to load only the docs relevant to your feat)
- Decisions index: [`docs/architecture/decisions/README.md`](docs/architecture/decisions/README.md)
- Coding and review standards: [`docs/development/coding-standards.md`](docs/development/coding-standards.md)
- Security review checklist & v1 audit gate: [`docs/development/security-guidelines.md`](docs/development/security-guidelines.md)
- Local development & Docker workflow: [`docs/development/local-setup.md`](docs/development/local-setup.md)
- Contributor guide: [`CONTRIBUTING.md`](CONTRIBUTING.md)
