- **Status:** planned
- **Last reviewed:** 2026-12-04
- **Owner:** Nebiyu
- **Implementation:** design

> **Placeholder (`[PLACEHOLDER]`):** Email delivery architecture is explicitly deferred until Task 4. Do not treat items below as decided design. For pending Plunk email-pipeline research, see [`../../research/plunk/workflows/README.md`](../../research/plunk/workflows/README.md) (the Plunk email-delivery snapshot will be added there after Task 4).

# Email Delivery Pipeline

## Planned Scope

- Single send pipeline across API, SMTP relay, campaigns, and workflows
- **Strict Stream Separation (`transactional` vs. `marketing`):** Tag every `Message` with `stream` from Day 1 so transactional mail (OTPs, receipts) ignores marketing opt-outs and disables open/click pixels by default, while marketing traffic uses separate SES Configuration Sets and enforces unsubscribes
- **Visual Sandbox Inbox (`lk_test_`):** Requests authenticated with `lk_test_` API keys run full validation and persist `Message(is_sandbox=True)` for inspection in the dashboard Sandbox Inbox without dispatching to AWS SES or costing quota
- Durable `Message` status machine transitions and out-of-order event ordering
- Request idempotency (`Idempotency-Key`) and quota reserve/commit/release coordination
- Amazon SES integration, RFC 5322 MIME construction, Custom Return-Path (`MAIL FROM` subdomain), continuous DNS drift alerts (`DEGRADED` status), and SNS/SQS feedback ingestion
- Per-tenant suppression rules (including dashboard/API suppression lookup with reason visibility and safe bounce override, while protecting `COMPLAINT` suppressions) and transient vs. terminal retry semantics
- **SES Simulator & Sink Testing (`Message.simulated`):** Stamp `@simulator.amazonses.com` sends as `simulated=True` so delivery/bounce logs fire for tests without distorting workspace bounce/complaint reputation metrics, plus `@example.com` / `@test.com` sink interception
- **Presigned S3/MinIO Attachment & Media Uploads:** Offload binary attachments/uploads to object storage instead of persisting multi-megabyte base64 payloads inside PostgreSQL

## Open Questions

1. **Direct SNS webhook vs. SNS-to-SQS buffering:** Should AWS SES feedback land directly on a signed Django HTTPS endpoint (like Plunk) or buffer through Amazon SQS consumed by workers? *(Rationale: Direct webhooks are simpler to deploy initially, whereas SQS absorbs massive bounce storms without overwhelming web dynos.)*
2. **Quota reserve-commit-release boundary:** Where inside the send transaction and Celery worker lifecycle do `billing.facade` reserve, commit, and release hooks fire so cancelled or SES-rejected emails never double-charge? *(Rationale: Locking down this state boundary prevents billing drift under worker crashes or retries.)*
3. **MIME & HTML compilation location:** Will template rendering, unsubscribe footer injection, and MIME assembly execute in the Celery worker (like Plunk) or partially at HTTP request time? *(Rationale: Two-pass vs. single-pass rendering changes latency, retry determinism, and attachment storage design.)*
4. **SES v2 vs. raw MIME v1 API:** Should we send via `boto3` `sesv2` (`SendEmail`) or construct MIME messages manually for full custom-header/DKIM flexibility? *(Rationale: Attachment encoding, `List-Unsubscribe` RFC 8058 headers, and tracking tag propagation depend directly on the chosen SES API surface.)*
5. **Per-tenant suppression lookup & stream branching:** How will `Suppression` lookups branch by `Message.stream` (`transactional` honoring hard bounces/complaints/manual blocks while ignoring marketing opt-outs, vs. `marketing` honoring all suppressions), and how will `Domain.status` (e.g. `VERIFIED`, `DEGRADED`) interact with pre-send validation? *(Rationale: Stream-scoped lookups and undefined `Domain.status` transitions must be locked in `mail` schema design before Task 4 implementation.)*
6. **Attachment storage threshold:** At what payload size do attachments move from Postgres storage to presigned or worker-fetched S3/MinIO objects? *(Rationale: Storing multi-megabyte base64 payloads directly in Postgres rows bloats transactional tables and backups.)*
7. **SES transient retry vs. timeout/permanent failure rules:** Which SES error codes trigger exponential Celery backoff versus terminal `failed` transition, and how do we prevent duplicate sends if an HTTP/SDK timeout occurs *after* SES already accepted the message? *(Note: our Plunk snapshot never resends after a temporary SES error; Lakio must distinguish transient SES throttling/5xx errors from permanent rejections.)* *(Rationale: Retrying permanently invalid messages wastes capacity, while blind retries after network timeouts risk double-sending.)*
8. **AWS SES per-workspace Tenant isolation & onboarding KYC (`Rule 9`):** How will we map each `Workspace` to an AWS SES Tenant / Configuration Set, gate new workspaces through sandbox/KYC vetting before bulk sending, and enforce bounce (`<2%` alert / `<3–4%` auto-pause) and complaint (`<0.08%`) reputation thresholds? *(Rationale: Isolating tenants inside SES and vetting bulk senders prevents one abusive workspace from degrading or pausing the shared AWS account.)*

This document will be promoted to `draft` when: Task 4 (the Plunk email sending pipeline and SES/SNS feedback investigation) is complete.
