- **Status:** accepted
- **Last reviewed:** 2026-12-06
- **Owner:** Nebiyu

# Agent Working Agreement (`AGENTS.md`)

Rules in this file apply to every AI coding agent working in this repository.

## 1. Workflow & Session Discipline

1. **Declare task mode before starting:** Explicitly state whether the task is **READ-ONLY** (research/audit, zero file writes) or **IMPLEMENTATION** (scoped edits/writes).
2. **Plan first, implement second; research by tier:** Present a concise file-level plan and get confirmation before large edits. Never produce unreviewed multi-file dumps. Research depth follows the question's tier in [`docs/product/open-questions-and-risks.md`](docs/product/open-questions-and-risks.md):
   - **Hard** (money, security, tenancy, delivery correctness): explain how Plunk solves it (with file evidence), the industry standard, Lakio's options, and a recommendation; record the decision in an ADR.
   - **Easy** (reversible, low risk): options and a recommendation in one short entry; no ADR.
   When the decision is the owner's, ask with multiple-choice options showing the industry standard and the recommendation. Explain concepts in plain language; the owner does not read code.
3. **One feat per session:** Keep each session scoped to a single vertical feat with fresh context and relevant documentation attached.
4. **Evidence over memory:** Cite exact file paths and line numbers for every research claim about Plunk or existing source code. Mark inferences separately from verified code behavior.
5. **Research snapshots are read-only:** Never modify files under [`docs/research/plunk/`](docs/research/plunk/README.md) outside an explicit new Plunk research task.
6. **Testing discipline:** Always write and run tests for authentication, authorization, tenancy, webhook, and billing changes. Never delete, skip, or relax test assertions to make a suite pass.
7. **ADR governance:** Any cross-cutting architectural change requires a new Architecture Decision Record under [`docs/architecture/decisions/`](docs/architecture/decisions/README.md), which is the single source of truth for architectural decisions.
8. **Folder-structure fidelity:** Follow [`docs/architecture/backend/application-structure.md`](docs/architecture/backend/application-structure.md) strictly. Do not create new apps, files, or folders outside that layout without proposing the improvement and getting human confirmation first.
9. **Local environment & Docker hygiene:** Follow [`docs/development/local-setup.md`](docs/development/local-setup.md) for local tooling (`uv` + `backend/.venv`), unified caches (`backend/.cache/`), and Docker Compose (`postgres` `5432`, `redis` `6379`, `minio` `9010`/`9011`). Never switch project settings/migrations from PostgreSQL to SQLite, never run `docker compose down -v` (which wipes persistent volumes), and never commit `.env`, `.venv/`, or `.cache/`.
10. **Per-feature documentation:** Every feature has one file, `docs/features/<app>/<feature>.md`, following [`docs/features/_template.md`](docs/features/_template.md): its contract (inputs, outputs, data, states, failures, security), decisions, and the tests that prove it, with example JSON and no code. Shared concepts are explained once in [`docs/development/concepts.md`](docs/development/concepts.md) and linked. Write the file when the feature's milestone starts, and keep it matching what was built.
11. **One fact, one home ([ADR-0014](docs/architecture/decisions/0014-documentation-structure.md)):** Put each rule, decision, or status in the one file that owns it (see [`docs/README.md`](docs/README.md)) and link to it elsewhere instead of copying it. Progress lives only in the current milestone's checklist and the "Current milestone" line of `PLAN.md`; never repeat counts such as endpoints or tests. Keep feature files near 800 words and architecture docs near 600.
12. **Session routine:** Start and end every session as described in [`docs/roadmap/README.md`](docs/roadmap/README.md#how-a-working-session-runs): open `PLAN.md` and the current milestone file; at the end, tick the checklist and update the question and risk registers.
13. **Security review & v1 exit audit:** Review [`docs/development/security-guidelines.md`](docs/development/security-guidelines.md) on every auth, tenancy, mail, webhook, billing, or SMTP feat. When finishing v1 (`P0`), remind the user in plain text to run a full security audit before starting v2 (`P1`).
14. **Mirror Plunk's dashboard, never its code ([ADR-0015](docs/architecture/decisions/0015-dashboard-mirrors-plunk-with-own-code.md)):** Logged-in screens copy Plunk's look and behavior closely, following [`docs/architecture/frontend/plunk-screen-map.md`](docs/architecture/frontend/plunk-screen-map.md), but every line of code is written for Lakio. Never paste Plunk source (code, CSS, class lists, assets): Plunk is AGPL-3.0 licensed.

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
2. **Doc freshness:** Behavior-changing PRs must update the affected docs in the same PR, bump `Last reviewed`, and keep the `Implementation: implemented | partial | design` header accurate. `backend/scripts/check_docs.py` checks every doc's header and fails on broken relative links; the root `python check.py` runs it with the other backend gates and `frontend/npm run check`.

## 4. References

- Project plan & current milestone: [`PLAN.md`](PLAN.md) (start every session here, then the current milestone file in [`docs/roadmap/`](docs/roadmap/README.md))
- Documentation map (which folder answers which question): [`docs/README.md`](docs/README.md)
- Decisions index: [`docs/architecture/decisions/README.md`](docs/architecture/decisions/README.md)
- Coding and review standards: [`docs/development/standards-and-testing.md`](docs/development/standards-and-testing.md)
- Security review checklist & v1 audit gate: [`docs/development/security-guidelines.md`](docs/development/security-guidelines.md)
- Local development & Docker workflow: [`docs/development/local-setup.md`](docs/development/local-setup.md)
- Contributor guide: [`CONTRIBUTING.md`](CONTRIBUTING.md)
