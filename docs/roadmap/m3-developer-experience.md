- **Status:** accepted
- **Last reviewed:** 2026-12-06
- **Owner:** Nebiyu

# M3: Developer Experience

## Goal

A developer can build and debug a whole integration without sending a real email or opening a support ticket.

## Status

`not started`.

## In scope

| Feature | What the user gets | App | Feature file |
| :--- | :--- | :--- | :--- |
| Sandbox Inbox | Sends with `lk_test_` keys run every check but land in a dashboard inbox instead of SES, free. Shows HTML, text, headers, attachments. | `mail` | `features/mail/sandbox-inbox.md` |
| API request logs | A searchable list of every `/v1` call with its status code and error. | `mail` | `features/mail/api-request-logs.md` |
| Outbound webhooks | Register a URL; receive signed `email.sent`, `email.delivered`, `email.bounced`, `email.complained` events, retried on failure. | `mail` | `features/mail/webhooks.md` |
| Health and config | `/health` for monitoring; `/config` tells a frontend which features are on. | `core` | `features/core/health-and-config.md` |
| Public API reference | A generated reference for `/v1/*`. | `core` | in `health-and-config.md` |
| Dashboard: overview counts | Sent / delivered / bounced counts for the workspace. | frontend | in `api-request-logs.md` |

## Out of scope

| Item | Where it went |
| :--- | :--- |
| Webhook replay UI, `delivery.throttle` | v2 |
| SDKs | v2 |
| CLI with local webhook forwarding | v3 |

## Questions to decide first

`DX-1`, `DX-2`, `DX-3`, `DX-4`.

## Concepts to understand

Showing untrusted HTML safely (sandboxed iframe, content security policy); signing webhooks with HMAC; retry schedules for outbound calls; protecting outbound calls from SSRF; data retention.

## Risks

R8 (v1 keeps growing).

## Exit demo

A developer tests end to end with `lk_test_` and sees the email in the Sandbox Inbox without touching SES.

## Checklist

- [ ] Decide `DX-1`, `DX-2`, `DX-3`, `DX-4`
- [ ] Write the feature files listed above
- [ ] Sandbox Inbox capture path (never calls SES), with tests
- [ ] Dashboard: Sandbox Inbox viewer, safely isolated
- [ ] API request logs and dashboard page, with tests
- [ ] Outbound webhooks: endpoints, signing, retries, SSRF protection, with tests
- [ ] `/health` and `/config`
- [ ] Public API reference published
- [ ] Dashboard: overview counts
- [ ] Exit demo works
- [ ] Security checklist reviewed for webhook changes
