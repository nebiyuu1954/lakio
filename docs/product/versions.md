- **Status:** accepted
- **Last reviewed:** 2026-12-06
- **Owner:** Nebiyu

# Versions

What each version is for. The features themselves live in the milestone and version files under [`../roadmap/`](../roadmap/README.md); this page only names them.

| Version | Goal | For | Apps added | Done when |
| :--- | :--- | :--- | :--- | :--- |
| **v1** | A paid, API-only transactional email service priced in ETB. | Developers sending OTPs, receipts, notifications. | `accounts`, `mail`, `billing` | 5–10 paying beta users and the v1 security audit resolved. |
| **v2** | Reach non-developers and marketing teams. | SMEs on WordPress/Odoo, marketing staff. | `marketing`, `smtp` sidecar | Set when v2 planning starts. |
| **v3** | Automation, inbound email, and scale. | High-volume senders, agencies, helpdesks. | `workflows` | Set when v3 planning starts. |

## v1 milestones

| Milestone | In one line |
| :--- | :--- |
| [M0: Foundation & Accounts](../roadmap/m0-foundation.md) | Accounts, workspaces, roles, invitations, audit log, API keys. |
| [External track](../roadmap/external-track.md) | SES production access, sending domain, paying AWS, business registration (runs alongside). |
| [M1: First Email](../roadmap/m1-first-email.md) | Verified domain and a single send through a worker to SES. |
| [M2: Reliable Delivery](../roadmap/m2-reliable-delivery.md) | Idempotency, batch, attachments, retries, SES feedback, suppression, message logs. |
| [M3: Developer Experience](../roadmap/m3-developer-experience.md) | Sandbox Inbox, API request logs, signed webhooks, health and config. |
| [M4: Money](../roadmap/m4-money.md) | ETB wallet, receipt top-ups, quota, VAT invoices. |
| [M5: Ops & Abuse](../roadmap/m5-ops-and-abuse.md) | Go-live review (KYC), auto-pause, rate limits, `MAIL FROM`, DNS drift, production hosting. |
| [M6: Paid Beta](../roadmap/m6-paid-beta.md) | Real paying users and the v1 security audit. |

Later: [v2](../roadmap/v2.md) and [v3](../roadmap/v3.md).

Features not yet placed in any milestone are scope questions `SC-*` in [`open-questions-and-risks.md`](open-questions-and-risks.md).

## Deliberately not planned

| Plunk has it | Lakio's choice |
| :--- | :--- |
| Stripe subscriptions and card verification | ETB wallet with receipts (v1), Chapa (v2). |
| One all-in-one container with runtime patching of the frontend | Separate containers ([`../research/plunk/infrastructure.md`](../research/plunk/infrastructure.md)). |
| SMTP server with direct database access | The v2 SMTP relay goes through Django (`SM-2`). |
