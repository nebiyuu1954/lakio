- **Status:** accepted
- **Last reviewed:** 2026-12-14
- **Owner:** Nebiyu

# M2: Reliable Delivery

## Goal

Sending is safe to retry, survives SES errors, and learns from bounces and complaints.

## Status

`in progress` (started 2026-12-10). Can be built against stand-ins (`IN-8`); only the real bounce-simulator demo waits on AWS.

## In scope

| Feature | What the user gets | App | Feature file |
| :--- | :--- | :--- | :--- |
| Idempotency | Retrying with the same `Idempotency-Key` never sends twice. | `mail` | `features/mail/idempotency.md` |
| Batch send | `POST /v1/emails/batch`, up to 100 emails per call. | `mail` | `features/mail/batch-send.md` |
| Attachments | Files sent with an email, stored in object storage, not the database. | `mail` | `features/mail/attachments.md` |
| Retries and SES rate limit | Temporary SES errors retried safely; workers never exceed the SES send rate. | `mail` | `features/mail/delivery-worker.md` (extended) |
| SES feedback | Delivered, bounced, and complained events from AWS update the message. Simulator sends do not count against reputation. | `mail` | `features/mail/ses-feedback.md` |
| Status machine | Message status only moves forward: `queued` → `sending` → `sent` → `delivered` / `bounced` / `complained`, or `failed`. | `mail` | in `send-email.md` |
| Suppression list | Hard bounces and complaints block the address for that workspace; members can see why and clear an accidental bounce (never a complaint). Dashboard page. | `mail` | `features/mail/suppressions.md` |
| Maintenance sweeps | Self-healing jobs for stuck messages, expired idempotency keys, and old data. Stuck API emails are re-queued after about a minute ([ADR-0006](../architecture/decisions/0006-background-jobs.md)). | `mail` | `features/mail/sweeps.md` |
| Dashboard: Messages | Search messages and open one to see its event timeline. | `mail`, frontend | `features/mail/logs.md` |

## Out of scope

| Item | Where it went |
| :--- | :--- |
| Outbound webhooks to customers | M3 |
| Per-workspace bounce rates and auto-pause | M5 |
| Open/click tracking | v2 |

## Questions to decide first

`EM-1`, `EM-5`, `EM-6`, `EM-7`, `EM-9`, `EM-10`, `EM-11`, `EM-12`, `EM-13`, `EM-14`, `WK-2`, `WK-3`, `WK-4`, `WK-6`, `WK-8`, `SC-8`.

## Concepts to understand

Idempotency; state machines and why status never moves backwards; verifying a signed message from AWS (SNS); retries with backoff and why a timeout is not a failure; rate limiting with a shared token bucket; object storage; periodic jobs (Celery Beat).

## Risks

R4 (one bad customer), R7 (spam placement).

## Exit demo

Sending to the SES bounce simulator suppresses the address, and a retried request with the same `Idempotency-Key` does not send twice.

**Until AWS works:** a sample bounce message in Amazon's format, fed to the feedback endpoint, suppresses the address. The real simulator run waits on AWS.

## Checklist

- [ ] Decide the questions above
- [x] Write the feature files listed above
- [x] Idempotency, with tests
- [x] Batch send, with tests
- [x] Attachments in object storage, with tests
- [x] Retry rules and shared SES rate limit, with tests
- [x] SES feedback endpoint with signature verification, with tests
- [x] Status machine rejects backward moves, with tests
- [x] Suppression list, lookup, and safe override, with tests
- [x] Maintenance sweeps, with tests
- [x] Dashboard: Messages list and detail, Suppressions page
- [x] Stand-in demo works (sample bounce message suppresses the address): `test_stand_in_demo_sample_bounce_blocks_the_next_send`
- [ ] Waiting on AWS: exit demo works with the real bounce simulator
- [ ] Security checklist reviewed for webhook and mail changes
