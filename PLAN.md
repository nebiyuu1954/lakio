- **Status:** accepted
- **Last reviewed:** 2026-11-29
- **Owner:** unassigned

# Lakio — Project Plan & Roadmap (`PLAN.md`)

> **Email delivery, made simple.** Email infrastructure for developers and businesses.

## End Goal

Build **Lakio** (`lakio`)—a reliable, multi-tenant **Amazon SES email infrastructure platform** for Ethiopia and regional developers (priced in ETB with local payment workflows)—while deeply learning **Django, PostgreSQL, Celery, and backend architecture** as a solo/small-team engineer.

- **Architecture:** 3-app P0 Django modular monolith (`accounts`, `billing`, and `mail` as pure Delivery Core) on one PostgreSQL schema ([ADR-0001](docs/architecture/decisions/0001-modular-monolith.md), [ADR-0009](docs/architecture/decisions/0009-p0-delivery-core-scope.md)), reserving `marketing` and `workflows` for P1/P2; **Option C** hybrid feature-sliced layout inside each app ([`application-structure.md`](docs/architecture/backend/application-structure.md)).
- **Core rule:** Understand every decision before writing code; build one vertical slice at a time with tests.

---

## Where We Are Now

### Phase 1: Initial Research, Foundation Docs & Architecture Review — `[x]` DONE

- [x] Explored the reference Plunk codebase (`plunk/`, commit `7e18c178209c60b9fe130ba91b544871b91789d8`, branch `next`).
- [x] Completed **Tasks 1–3** (Plunk repo overview, system architecture, auth, authorization, and multi-tenancy snapshots under [`docs/research/plunk/`](docs/research/plunk/README.md)).
- [x] Audited Resend, Twilio SendGrid, Postmark, Mailgun, Mailtrap, Brevo, and Plunk to finalize our v1/v2/v3 feature roadmap, roles (`OWNER`, `ADMIN`, `DEVELOPER`, `ACCOUNTANT`, `VIEWER` in v1; `MARKETER` in v2), and P0 target upgrades (`lk_test_` Sandbox Inbox, `Workspace.status` lifecycle, `stream` separation, custom `MAIL FROM` + DNS drift alerts, manual suppression override, and `WorkspaceInvitation`).
- [x] Locked foundational stack, naming, and security decisions ([ADR-0001](docs/architecture/decisions/0001-modular-monolith.md) through [ADR-0010](docs/architecture/decisions/0010-lakio-naming-and-key-prefixes.md), with [ADR-0003](docs/architecture/decisions/0003-api-key-hashing.md) superseded by [ADR-0007](docs/architecture/decisions/0007-api-key-lookup-and-sandbox-keys.md)), Option C folder layout ([`application-structure.md`](docs/architecture/backend/application-structure.md)), and P0 `accounts` design ([`database-design.md`](docs/architecture/backend/database-design.md), [`authentication.md`](docs/architecture/backend/authentication.md), [`authorization-and-tenancy.md`](docs/architecture/backend/authorization-and-tenancy.md)).
- [x] Created [`docs/README.md`](docs/README.md) with a **Task-to-Doc Routing Table** and [`billing.md`](docs/architecture/backend/billing.md) placeholder for the v1 manual CBE/Telebirr receipt flow.
- [x] Completed full documentation consistency & architecture review (all `accounts` Slice-1 specs ready under **Lakio** branding).

---

## Every Feature by Version — Real Scenarios & Why

> **Decision boundary:** `accounts` core architecture and **Lakio** naming/prefixes are backed by accepted ADRs ([ADR-0001](docs/architecture/decisions/0001-modular-monolith.md)–[ADR-0010](docs/architecture/decisions/0010-lakio-naming-and-key-prefixes.md)). Items below for `mail`, `billing`, and v2/v3 are **Target Scope**—their exact schemas and any remaining ADRs will be finalized after Tasks 4 & 6 and their design reviews.

### Version 1 (`P0` — Sellable Developer & Business Email Gateway)

*Active apps: `accounts`, `billing`, `mail` (pure Delivery Core), plus `smtp` sidecar. Goal: Ethiopian startups, fintechs, and offices can test safely, verify a domain, top up ETB, and send reliable transactional emails via API or SMTP.*

| Feature | Real-World Scenario (Who uses it & how) | Why it MUST be in v1 |
| :--- | :--- | :--- |
| **1. Accounts, Workspaces, Invites & Roles** (`accounts`) | Founder creates a Workspace (`OWNER`), emails a pending invite (`WorkspaceInvitation`) to Dawit (`Developer`) and Selam (`Accountant`). Selam uploads bank receipts without ever touching API keys or reading user OTP emails. | Real Ethiopian companies require separating IT/dev credentials from finance/VAT staff. |
| **2. Scoped Hashed Keys (`lk_live_` / `lk_test_`)** (`accounts`) | Dawit creates a `sending_access` key for production and rotates keys with zero downtime. When building locally before KYC is approved, he uses `lk_test_` safely. | Stops single-key leaks, allows zero-downtime rotation, and powers pre-live Sandbox testing. |
| **3. `lk_test_` Visual Sandbox Inbox & Workspace Lifecycle** (`accounts` + `mail`) | A newly signed-up workspace starts in `SANDBOX` ("not live yet"). Emails sent with `lk_test_` never touch AWS SES or cost ETB—instead they land in a **Sandbox Inbox** in the dashboard so devs inspect HTML, headers, and attachments before going `ACTIVE`. | Unblocks onboarding/testing before domain DNS or KYC approval without risking AWS SES reputation. |
| **4. Single & Batch Transactional API + Idempotency** (`mail`) | App calls `POST /v1/emails` for OTPs; if mobile internet drops and retries with the same `Idempotency-Key`, only **1** OTP sends. Payroll uses `/batch` (up to 100 emails/call). | Core product; idempotency prevents duplicate OTPs/receipts on flaky connections. |
| **5. Drop-In SMTP Relay (`587`/`465`)** (`smtp` sidecar) | A Bole travel agency on WordPress or Odoo pastes `smtp.lakio.et` + `lk_live_` key into settings and immediately gets inbox delivery with zero code changes. | Unlocks non-developer Ethiopian SMEs immediately. |
| **6. Custom Domains (DKIM/SPF/DMARC), `MAIL FROM` & DNS Drift Alerts** (`mail`) | Client adds `mail.fintech.et` + custom Return-Path (`bounce.fintech.et`). Beat periodically re-checks DNS and flags `DEGRADED` if someone deletes a record in cPanel/Cloudflare. | Required for Primary Inbox placement and strict DMARC alignment. |
| **7. Stream Separation (`transactional` vs. `marketing`) & SES Tenant Isolation** (`mail`) | `transactional` OTPs ignore marketing opt-outs and disable tracking pixels; each workspace maps to an isolated AWS SES Tenant / Config Set with auto-pause (`SUSPENDED`) on high bounce/complaint rates. | Prevents one bad tenant or newsletter from tainting OTPs or your master AWS SES account. |
| **8. SES/SNS Feedback, Status Machine & Suppression Override** (`mail`) | Hard bounces/complaints move `Message` monotonically and suppress the address per workspace. Admins/Devs can inspect suppression reasons and safely clear accidental hard-bounce blocks (while protecting `COMPLAINT`s). | Required for AWS SES Production Access and real-world supportability. |
| **9. Signed Outbound Webhooks** (`mail`) | App receives signed `POST` callbacks (`email.delivered`, `email.bounced`) so it marks bad user emails invalid in real time. | Baseline developer expectation from Resend/SendGrid. |
| **10. ETB Wallet + Manual CBE/Telebirr Receipts + VAT** (`billing`) | `Accountant` transfers ETB via CBE/Telebirr, uploads the transfer screenshot + TIN/VAT info; platform staff approves in Django Admin to credit the wallet (`reserve -> commit -> release` quota). | Generates revenue on Day 1 without blocking on Chapa/Telebirr API merchant paperwork. |
| **11. Developer `ApiRequest` & Delivery Logs + `/config` / `/health`** (`mail` / `core`) | Dawit searches logs to see `200 Accepted -> Delivered in 1.4s` or debug `422` errors; `/config` exposes instance flags to any frontend; `/health` monitors Postgres/Redis. | Cuts support tickets and cleanly decouples backend from any future frontend. |

### Version 2 (`P1` — Marketing, Reusable Templates & Automated Billing)

*Apps added: `marketing` (separate Django app calling `mail/facade.py`) + `Marketer` role.*

| Feature | Real-World Scenario | Why wait until v2? |
| :--- | :--- | :--- |
| **1. `Marketer` Role + Hosted Versioned Templates** (`accounts` / `marketing`) | Communications staff edit welcome/promo templates (`{{first_name}}`) and send campaigns without touching DNS, API keys, or billing. | v1 developers already render HTML in their own code; keeping marketing out ships v1 months faster. |
| **2. Contacts, CSV Import, Segments, Broadcasts & RFC 8058 Unsubscribe** (`marketing`) | E-commerce store imports 15k contacts, builds dynamic segments, sends a campaign with **Gradual Sending** over 4 hours, and gives recipients a 1-click unsubscribe/preference center. | ~5,000+ lines in Plunk; belongs cleanly in a separate `marketing` app after v1 delivery works. |
| **3. Pre-Send Validation (`POST /v1/verify`) & Blocklists** (`marketing` / `mail`) | Catches `gmial.com` typos and disposable domains during CSV imports before hitting SES. | Highest ROI once bulk contact lists and broadcasts exist. |
| **4. Automated Chapa Top-Ups + Webhook Replay UI + `delivery.throttle` + Open/Click Tracking** | Instant 24/7 ETB payments via Chapa into the existing v1 `Wallet` ledger; devs replay missed webhooks and throttle noisy alerts (`1 per 24h per order_id`). | Plugs into v1 foundations once merchant paperwork and core delivery are proven. |
| **5. Typed SDKs (Python, JS/TS, PHP)** | Generated from `drf-spectacular` OpenAPI schema once `/v1/*` stabilizes. | Avoids maintaining SDKs while v1 contracts are still settling. |

### Version 3 (`P2` — Automation, Inbound & Enterprise Scale)

*Apps added: `workflows` (optional separate Django app).*

| Feature | Real-World Scenario | Why wait until v3? |
| :--- | :--- | :--- |
| **1. Event-Triggered Workflow Engine** (`workflows`) | Track `user.signed_up` -> wait 2 days -> branch on verification -> send reminder or trigger outbound webhook (with SSRF defense). | ~3,670 lines of state-machine complexity in Plunk; unnecessary for v1/v2 revenue. |
| **2. Inbound Email Parsing & Threaded Inboxes** | Replies to `support@company.et` are parsed by SES into JSON + attachments for helpdesk apps. | Requires receipt rules, MIME parsing, and storage quotas. |
| **3. Multi-Brand Agency Billing, Dedicated IPs + Warmup, CLI & MCP Server** | Agencies pool billing across client brands; high-volume senders warm up Dedicated IPs over 3 weeks; devs stream local webhooks via CLI. | Dedicated IPs hurt deliverability below ~100k+ emails/month per client. |

---

## Next Steps (In Order)

### Step 1: Understand Every Doc File & Finalize Foundation Docs — `[x]` DONE

Walked through all 4 doc batches in plain English and aligned every `accounts` spec and ADR:
- [x] **Batch 1:** Root & governance docs (`README.md`, `AGENTS.md`, `CONTRIBUTING.md`, `PLAN.md`, `docs/README.md`, `domain-glossary.md`, `coding-standards.md`).
- [x] **Batch 2:** Architecture Decision Records (`ADR-0001` to `ADR-0010`, including `0003` superseded by `0007` and `0010` adopting **Lakio**).
- [x] **Batch 3:** `accounts` target specs (`system-overview.md`, `application-structure.md`, `authentication.md`, `authorization-and-tenancy.md`, `database-design.md`).
- [x] **Batch 4:** Plunk research snapshots (`docs/research/plunk/`) and `planned` placeholders (`email-delivery.md`, `billing.md`, `workers/`, `smtp/`, `frontend/`, `infrastructure/`, `development/`).

### Step 2: Week 0 Dependency De-Risking (AWS SES) — `[ ]` NEXT OPTION

- [ ] Set up an AWS SES sandbox account, verify one domain, send one test email via `boto3`, and submit the AWS SES Production Access request early.

### Step 3: Phase 2 — Complete Remaining P0 Research & Design Specs — `[ ]`

- [ ] **Task 4 (Plunk Send Pipeline & Feedback):** Inspect Plunk's email send path, MIME builder, retries, and SNS bounce/complaint handling -> promote [`email-delivery.md`](docs/architecture/backend/email-delivery.md) and design `mail` P0 tables.
- [ ] **P0 Billing Design:** Design `billing` P0 tables and flows in [`billing.md`](docs/architecture/backend/billing.md) (ETB prepaid wallet, manual CBE/Telebirr receipt screenshot upload to S3/MinIO + Admin approval, VAT invoice fields, quota reserve/commit/release).
- [ ] **Task 6 (Workers, Queues & SMTP):** Finalize Celery queue topology, sweeps, and SMTP sidecar auth boundary -> accept [ADR-0006](docs/architecture/decisions/0006-background-jobs.md) and promote [`workers/README.md`](docs/architecture/backend/workers/README.md), [`smtp/README.md`](docs/architecture/backend/smtp/README.md), and [`infrastructure/README.md`](docs/architecture/infrastructure/README.md).
- [ ] **API & Service Conventions:** Finalize [`api/README.md`](docs/architecture/backend/api/README.md) and [`services-and-domain-logic.md`](docs/architecture/backend/services-and-domain-logic.md) alongside the first vertical slice.

### Step 4: Phase 3 — Build P0 (Sellable Developer MVP) — `[ ]`

Strict build sequence (`accounts -> mail (with billing/facade.py stub) -> billing -> smtp -> ops`), one vertical slice per week (`model -> service -> endpoint -> tests -> explain-back`):
- [ ] **1. Skeleton & CI:** Django 5.x project (`accounts`, `mail`, `billing`), Docker Compose (Postgres, Redis, MinIO), `ruff`, `mypy`, `import-linter`, `pytest`, OpenAPI check; promote [`local-setup.md`](docs/development/local-setup.md) and [`testing.md`](docs/development/testing.md).
- [ ] **2. `accounts` Foundation:** Custom `User` (`email` login), session auth + DRF CSRF bootstrap, `Workspace` (`SANDBOX`/`PENDING_REVIEW`/`ACTIVE`/`SUSPENDED`), `WorkspaceMembership` (`OWNER`, `ADMIN`, `DEVELOPER`, `ACCOUNTANT`, `VIEWER`), `WorkspaceInvitation`, hashed `ApiKey` (`lk_live_`/`lk_test_`, `pepper_version`), `AuditEvent`, DRF error envelope, and cross-tenant isolation tests.
- [ ] **3. `mail` Send Path & Feedback:** `POST /v1/emails` (single + batch), `lk_test_` Sandbox Inbox, `Idempotency-Key`, durable `Message` status machine, Celery + `boto3` SES delivery (calling a thin `billing/facade.py` allow-all stub until step 4 ships), SNS/SQS bounce/complaint suppression, custom domains (DKIM/SPF/DMARC/`MAIL FROM`), and signed outbound webhooks.
- [ ] **4. `billing` Money & Quota:** ETB wallet, manual CBE/Telebirr receipt upload + Admin approval, VAT fields, and real `reserve_quota()` / `commit_usage()` / `release_quota()` replacing the step-3 facade stub.
- [ ] **5. SMTP Sidecar & Ops/Abuse:** Separate SMTP relay authenticating via API keys, workspace pause/KYC guardrails, Sentry, rate limits -> **Beta with 5–10 Ethiopian developers/offices**.
- [ ] **6. V1 Exit Security Audit Gate:** Before starting v2 (`P1`), remind the user and run a full security audit on the completed v1 codebase (using `security-audit-skill` against [`docs/development/security-guidelines.md`](docs/development/security-guidelines.md)) and resolve confirmed findings before building `marketing` or Chapa features.

### Step 5: Phase 4 (P1 Growth) & Phase 5 (P2 Scale) — `[ ]` LATER

- [ ] **P1 (Resend-like + Marketing basics):** Versioned templates, contacts, CSV import, pre-send validation, dynamic segments, campaigns, signed webhook retries/replay, Chapa automated top-ups.
- [ ] **P2 (Plunk parity & scale):** Workflow automation engine, inbound email parsing/threading, SDKs/CLI, Telebirr API, dedicated IPs (extract `mail` only if sustained volume reaches 5–10M emails/month).
