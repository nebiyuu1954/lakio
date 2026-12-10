- **Status:** accepted
- **Last reviewed:** 2026-12-09
- **Owner:** Nebiyu

# M1: First Email

## Goal

A developer verifies a domain and sends one email through the API, delivered by a background worker through SES.

## Status

`in progress` (current milestone). Built against stand-ins while the AWS account waits on a card problem; the real-SES steps are marked "waiting on AWS".

## In scope

| Feature | What the user gets | App | Feature file |
| :--- | :--- | :--- | :--- |
| Sending domains | Add a domain, copy the DKIM records (and a recommended DMARC record) into DNS, press "verify", see its status. Dashboard Domains page. | `mail` | [`features/mail/domains.md`](../features/mail/domains.md) |
| Single send API | `POST /v1/emails` (from, to, subject, HTML/text) returns a message id; `GET /v1/emails/{id}` shows its status. Every message is tagged `transactional`. | `mail` | `features/mail/send-email.md` |
| Background sending | The API saves the message and answers at once; a Celery worker sends it to SES. | `mail` | `features/mail/delivery-worker.md` |
| Billing stub | An "always allow" check so sending works before M4. | `billing` | (replaced by M4's quota feature) |

**Manual step until M5:** platform staff set a workspace to `ACTIVE` in Django Admin so it can send live.

## Out of scope

| Item | Where it went |
| :--- | :--- |
| Idempotency, batch, attachments, retries, bounce handling | M2 |
| `lk_test_` Sandbox Inbox | M3 |
| Real billing | M4 |
| Custom `MAIL FROM`, DNS drift alerts, KYC | M5 |
| Templates, scheduled sends | v2 |

## Questions to decide first

`WK-0`, `WK-1`, `WK-7`, `IN-2`, `IN-3`, `IN-8`, `DM-1` to `DM-7`, `EM-3`, `EM-4` in [`../product/open-questions-and-risks.md`](../product/open-questions-and-risks.md).

## Concepts to understand

DNS records for email (DKIM, SPF, DMARC); what a background job and a queue are; database transactions and why jobs are queued only after the commit; why a worker re-checks the workspace in the database instead of trusting the job; the `/v1` API key plane vs the dashboard session plane.

## Risks

R1 (SES access), R7 (spam placement).

## Exit demo

A `curl` request with an `lk_live_` key puts an email in a Gmail inbox from a verified domain.

**Until AWS works:** the same request lands in the local catch-all inbox, and tests against the fake AWS prove the request sent to SES is correct. That makes M1 `built`; the Gmail demo then makes it `done`.

## Checklist

Build order (decided 2026-12-06): the send path first, because it can be seen working in the local inbox before AWS is ready; Domains second, since its real verification waits on AWS. Until Domains exists, local stand-in mode lets any domain send.

- [x] Decide `WK-0` (accept ADR-0006), `WK-1`, `WK-7`, `IN-3`
- [x] Decide `DM-1`, `EM-3`, `EM-4`
- [x] Decide `IN-8`
- [ ] Decide `IN-2` (SES region; waits on AWS, not needed for stand-ins)
- [x] Set up the stand-ins: Mailpit in Docker Compose, fake AWS (`moto`) in tests, one setting to choose
- [x] Write `send-email.md` and `delivery-worker.md`
- [x] `Message` model and `/v1` routing with API key authentication
- [x] `POST /v1/emails` and `GET /v1/emails/{id}`, with tenancy and lifecycle tests
- [x] Celery send task and SES client, queued after commit, crash-safe settings, with tests
- [x] Billing "allow all" stub behind the billing facade
- [x] Stand-in demo works (email appears in the local catch-all inbox)
- [x] Write `domains.md`
- [x] Domains: model, verify against SES (fake in tests), endpoints, tests; remove the "any domain" stand-in rule
- [x] Dashboard: Domains page
- [ ] Waiting on AWS: real domain verified in SES
- [ ] Waiting on AWS: exit demo works against SES (sandbox recipient until production access)
- [x] Security checklist reviewed for mail and API key changes (`SEC-1`, `SEC-2`)
