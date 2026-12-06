- **Status:** accepted
- **Last reviewed:** 2026-12-06
- **Owner:** Nebiyu

# M5: Ops & Abuse

## Goal

Lakio runs in production, vets new customers, and protects the shared SES account from any one bad sender.

## Status

`not started`. Go-live review, auto-pause, and rate limits can be built against stand-ins (`IN-8`). Production hosting and custom `MAIL FROM` need a working card and AWS.

## In scope

| Feature | What the user gets | App | Feature file |
| :--- | :--- | :--- | :--- |
| Go-live review (KYC) | A workspace applies to go live (business details, domain, what it sends); staff approve or reject; status moves `SANDBOX` → `PENDING_REVIEW` → `ACTIVE`. Replaces the M1 manual step. | `accounts` | `features/accounts/go-live-review.md` |
| Reputation and auto-pause | Bounce and complaint rates tracked per workspace in SES; a warning, then automatic `SUSPENDED`. | `mail` | `features/mail/reputation.md` |
| Rate limits | Per-workspace limits on `/v1` requests and sends. | `mail` | `features/mail/rate-limits.md` |
| Custom `MAIL FROM` | Bounces return through the customer's own subdomain for full DMARC alignment. | `mail` | in `domains.md` |
| DNS drift alerts | A daily check marks a domain `DEGRADED` if a DNS record disappears and tells the workspace. | `mail` | in `domains.md` |
| Production hosting | Deployment, secrets, backups, runbooks, Sentry. | infrastructure | `architecture/infrastructure.md` |

## Out of scope

| Item | Where it went |
| :--- | :--- |
| Dedicated IPs | v3 |
| Signup bot protection, staff alerts for go-live requests | Scope questions `SC-3`, `SC-5` |

## Questions to decide first

`EM-8`, `BZ-2`, `WK-5`, `IN-1`, `IN-4`, `IN-5`, `DX-5`.

## Concepts to understand

Sender reputation and why AWS watches bounce and complaint rates; SES configuration sets; KYC; containers and Docker Compose in production; secrets management and key rotation; backups and restore tests; error tracking.

## Risks

R4 (one bad customer), R7 (spam placement), R10 (AWS costs). Background: [protecting the AWS account and the cost curve](../research/market/ethiopia-economics-and-compliance.md).

## Exit demo

An abusive test workspace is paused automatically, and a new workspace goes `SANDBOX` → `ACTIVE` through KYC approval.

## Checklist

- [ ] Decide the questions above
- [ ] Write the feature files and the infrastructure doc
- [ ] Go-live review and staff approval, with tests
- [ ] Per-workspace SES tracking and auto-pause, with tests
- [ ] Rate limits, with tests
- [ ] Custom `MAIL FROM` and DNS drift sweep, with tests
- [ ] Production deployment with secrets, backups (restore tested), Sentry
- [ ] Runbooks for PostgreSQL, Redis, and SES failures
- [ ] Exit demo works
- [ ] Security checklist reviewed for abuse and tenancy changes
