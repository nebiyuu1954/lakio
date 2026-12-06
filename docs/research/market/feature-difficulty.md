- **Status:** snapshot
- **Last reviewed:** 2026-12-06
- **Owner:** Nebiyu
- **Source:** "Local Email Gateway Blueprint" research report, November 2026 (Revision 2)

> **Research, not decisions.** Prices, exchange rates, tax rules, and AWS terms here were true when researched (November 2026) and change often. Check them again before building on them. What Lakio decided lives in [`docs/architecture/decisions/`](../../architecture/decisions/README.md) and [`docs/roadmap/`](../../roadmap/README.md). Numbers in square brackets point to [`sources.md`](sources.md).

# Feature Difficulty and Local Importance

Twenty email-platform features ranked from easiest to hardest to build, with how much each matters to customers in Addis Ababa.

## Feature Engineering Difficulty and Local Importance (List 8)

To keep your initial build lean and prevent multi-month feature creep, **List 8** ranks 20 essential and advanced features strictly from **Low (easiest)** to **Very High (hardest)** engineering difficulty, stating each item's build difficulty, local commercial importance in Addis Ababa, and recommended launch phase.

### List 8: Features Ranked by Build Difficulty and Addis Ababa Importance

| Rank | Feature | Build Difficulty | Importance (Addis Market) | Recommended Phase & Engineering Rationale |
| :---- | :---- | :---- | :---- | :---- |
| **1** | **Scoped API Keys & Bearer Auth** (full_access vs. sending_access) | **Low** | **Critical** | **Phase 1 (MVP).** Hashed token lookup (with prefix such as eg_live_) cached in Redis; standard developer security baseline [56]. |
| **2** | **Single Transactional Send REST API & Attachments** | **Low** | **Critical** | **Phase 1 (MVP).** Validate JSON payloads via Django Ninja, cap attachment sizes to contain $0.12/GB SES costs, and enqueue to Celery [13]. |
| **3** | **Test Mode & Sink Addresses** (@example.com / dry-run keys) | **Low** | **High** | **Phase 1 (MVP).** Intercept test domains before SES dispatch so local devs testing OTPs never spike your bounce rate [81]. |
| **4** | **Idempotency Keys & Per-Tenant Rate Limiting** | **Low** | **High** | **Phase 1 (MVP).** Redis atomic keys (24-hour TTL) stop duplicate OTPs or receipts during unstable mobile/office internet retries [54]. |
| **5** | **HTML/Text Templates with Variables (Liquid/Jinja)** | **Low** | **High** | **Phase 1 (MVP).** Store versioned templates in PostgreSQL and render safely server-side so office staff edit invoice or OTP copy without developer intervention [36]. |
| **6** | **Batch Send API (up to 100 emails/call) & Scheduled Sends** | **Low–Medium** | **High** | **Phase 1 (MVP).** Fan out batch payloads into Celery jobs and poll or schedule delayed tasks for future delivery windows [34]. |
| **7** | **Multi-User Workspaces & RBAC (including Accountant Role)** | **Medium** | **High** | **Phase 1 (MVP).** Ethiopian offices separate IT (API/DNS) from Finance (invoices/payments); a dedicated Accountant role removes corporate procurement friction [120]. |
| **8** | **ETB Billing, Prepaid Credits & Local Gateways (Chapa / CBE / Telebirr)** | **Medium** | **Critical** | **Phase 1 (MVP).** Your primary local moat. Launch with Chapa (~1 week integration once licensed) plus CBE bank-transfer invoice approval; pursue Telebirr direct in parallel (>3 months onboarding) [9]. |
| **9** | **Custom Domain Onboarding & DNS Verification (DKIM/SPF/DMARC)** | **Medium** | **Critical** | **Phase 1 (MVP).** Call SES CreateEmailIdentity, surface exact CNAME/TXT records, poll verification status, and alert clients if they later break their DNS [45]. |
| **10** | **SES Event Pipeline (SNS → SQS), Searchable Logs & Auto Suppression** | **Medium** | **Critical** | **Phase 1 (MVP).** Required to pass AWS SES Production Access review; ingest deliveries, opens, clicks, bounces, and complaints into per-tenant suppression tables [49]. |
| **11** | **Signed Outbound Webhooks with Exponential Retries & Replay** | **Medium** | **High** | **Phase 1 (MVP).** HMAC-SHA256 signed POSTs with SSRF validation (blocking private IP ranges), exponential retry queues, and dashboard replay [51]. |
| **12** | **Drop-In SMTP Relay Service (Ports 587 / 465)** | **Medium** | **Critical** | **Phase 1 (MVP).** Immediate unlock for Addis Ababa offices running WordPress, Odoo, cPanel forms, or local ERPs that can swap SMTP credentials in minutes without touching code [38]. |
| **13** | **Pre-Send Validation & Wildcard Blocklists** | **Medium** | **High** | **Phase 2 (Growth).** Syntax checks, MX verification, typo suggestions, and disposable-domain/TLD blocklists cut hard bounces before SES ever touches a message [58]. |
| **14** | **Contacts, Dynamic Segmentation, Broadcasts & Unsubscribe Center** | **Medium–High** | **High** | **Phase 2 (Growth).** Dynamic SQL/JSONB filtering, paced campaign dispatch (gradual sending), and hosted 1-click opt-out pages [31]. |
| **15** | **Concurrency-Safe Delivery Throttling (delivery.throttle)** | **Medium–High** | **Medium** | **Phase 2 (Growth).** Requires distributed Redis/PostgreSQL locking across rolling windows and custom keys to guarantee at-most-once alerts under load [62]. |
| **16** | **Official Multi-Language SDKs (JS/TS, Python, PHP, .NET) & CLI** | **Medium–High** | **High** | **Phase 2 (Growth).** Auto-generate typed client libraries from your OpenAPI 3.1 schema to serve local JavaScript, Python, PHP/Laravel, and .NET developers cheaply [19]. |
| **17** | **Multi-Tenant Reputation Defense & AWS SES Tenant Orchestration** | **High** | **Critical** | **Phase 1 (MVP) / Ongoing.** Provision isolated AWS SES Tenants and Configuration Sets per customer, enforce bounce (<2% alert, <3%–4% auto-pause) and complaint (<0.08%) guardrails, and vet bulk senders [139]. |
| **18** | **Inbound Email Parsing, Threading & Hosted Inboxes** | **High** | **Low–Medium** | **Phase 3 (Scale).** SES receipt rules or Mail Manager, S3 MIME parsing, attachment decoding, reply threading, spam filtering, and mailbox storage quotas [13]. |
| **19** | **No-Code Cross-Client Drag-and-Drop Email Editor** | **Very High** | **Medium–High** | **Phase 2 (integrate existing component).** Do not build cross-client email HTML layout generation from scratch—embed an existing visual or MJML editor inside React instead [64]. |
| **20** | **Visual DAG Automation Workflow Engine & A/B Split Testing** | **Very High** | **Medium** | **Phase 3 (Scale).** Distributed stateful workflow execution with durable multi-week timers, conditional branching, crash recovery, and holdout/split-test analytics [46]. |

Your highest-leverage Phase 1 MVP combines Low-to-Medium transactional APIs, a **drop-in SMTP relay** for local WordPress/ERP offices, **ETB billing via Chapa and CBE transfers**, automated **DKIM/SPF/DMARC onboarding**, and **AWS SES Tenant isolation** so a single careless customer cannot jeopardize your AWS account [9].

## Where each feature lands in Lakio

The report's Phase 1/2/3 labels are its own suggestion. Lakio's actual placement, from [`docs/roadmap/`](../../roadmap/README.md):

| # | Feature | Lakio |
| :--- | :--- | :--- |
| 1 | Scoped API keys | [M0](../../roadmap/m0-foundation.md), built |
| 2 | Single send API, attachments | Send in [M1](../../roadmap/m1-first-email.md); attachments in [M2](../../roadmap/m2-reliable-delivery.md) |
| 3 | Test mode and sink addresses | Sandbox Inbox in [M3](../../roadmap/m3-developer-experience.md) |
| 4 | Idempotency, per-tenant rate limits | Idempotency in M2; rate limits in [M5](../../roadmap/m5-ops-and-abuse.md) |
| 5 | Templates with variables | [v2](../../roadmap/v2.md) |
| 6 | Batch send, scheduled sends | Batch in M2; scheduled sends proposed for v2 |
| 7 | Workspaces and roles, including Accountant | M0, built (Lakio adds an Owner role) |
| 8 | Birr billing and local payments | [M4](../../roadmap/m4-money.md) with bank and Telebirr receipt top-ups; Chapa in v2, direct Telebirr API in [v3](../../roadmap/v3.md) |
| 9 | Domain onboarding and DNS checks | M1; DNS drift alerts in M5 |
| 10 | SES event pipeline, logs, suppression | Feedback and suppression in M2; API request logs in M3 |
| 11 | Signed outbound webhooks | M3; replay UI in v2 |
| 12 | SMTP relay | v2 |
| 13 | Pre-send validation, blocklists | v2 |
| 14 | Contacts, segments, campaigns, unsubscribe | v2 |
| 15 | `delivery.throttle` | v2 |
| 16 | SDKs and CLI | SDKs in v2; CLI in v3 |
| 17 | Reputation defense and SES tenant isolation | M5 |
| 18 | Inbound email | v3 |
| 19 | Drag-and-drop editor | Not planned; v2 has hosted templates |
| 20 | Workflow engine, A/B tests | v3 |

