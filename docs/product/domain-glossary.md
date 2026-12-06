- **Status:** accepted
- **Last reviewed:** 2026-12-06
- **Owner:** Nebiyu

# Domain Glossary

The names Lakio uses in docs, models, APIs, and code, so everyone means the same thing. This file defines **words**; the ideas behind them (tenancy, idempotency, state machines) are explained once in [`concepts.md`](../development/concepts.md). The tag after each term says when it arrives: **built** (M0) or the milestone or version that brings it.

## Plunk words we renamed

| Plunk term | Lakio term | Why we renamed it |
| :--- | :--- | :--- |
| `Project` | `Workspace` | The usual name for a team's space in multi-customer SaaS, and it avoids clashing with Django's own "project" |
| `Email` (database row) | `Message` | Keeps a sent message apart from an email address or the email protocol |
| `Event` | `EmailEvent` | Keeps delivery events apart from `AuditEvent` and from trigger events |

## Accounts (built)

- **Workspace:** one customer's private space. It owns everything else: members, API keys, domains, messages, and the birr balance. Nothing crosses from one workspace to another.
- **Workspace status:** the five stages a workspace moves through: `SANDBOX` (new, test sending only), `PENDING_REVIEW` (asked to go live), `ACTIVE` (live sending), `SUSPENDED` (paused by Lakio), `ARCHIVED` (closed, read-only). It decides what sending and changes are allowed ([ADR-0008](../architecture/decisions/0008-workspace-ownership-and-lifecycle.md), [ADR-0011](../architecture/decisions/0011-suspended-workspace-recovery-and-archiving.md)).
- **Membership and role:** a person's seat in a workspace, with one role: `OWNER`, `ADMIN`, `DEVELOPER`, `ACCOUNTANT`, or `VIEWER`. The role decides what they can see and do in the dashboard. Each workspace has exactly one owner.
- **Invitation:** an emailed link that adds a person to a workspace with a chosen role once they accept.
- **API key:** the secret a program sends with each request. Only a hash of it is stored. `lk_live_` keys send real email; `lk_test_` keys are for testing ([ADR-0010](../architecture/decisions/0010-lakio-naming-and-key-prefixes.md)).
- **API key scope:** what a key may do: `sending_access` (send only) or `full_access` (send plus manage domains and webhooks) ([ADR-0013](../architecture/decisions/0013-api-key-lifecycle-scope-and-expiry.md)).
- **AuditEvent:** a permanent record of who changed what in a workspace (a role change, a revoked key), shown on the Audit tab.

## Sending (M1 to M3)

- **Message (M1):** the saved record of one outgoing email and its delivery status.
- **Stream (M1):** the kind of traffic. Every v1 message is `transactional` (OTPs, receipts, notices); `marketing` arrives with campaigns in v2.
- **Send (M1):** checking an email request, saving it as a queued `Message`, holding quota, and queuing the work to deliver it.
- **Accept (M1):** Lakio's API confirming a request passed its checks and was queued, or Amazon SES returning a `MessageId`. It does not mean delivered.
- **Deliver (M2):** the recipient's mail server confirming it took the message (reported by SES through SNS).
- **EmailEvent (M2):** one thing that happened to a message: delivered, bounced, or complained. Open and click tracking come later.
- **Bounce (M2):** a failed delivery. **Soft** means temporary (a full mailbox) and may work on retry. **Hard** means permanent (no such address) and suppresses the address at once.
- **Complaint (M2):** the recipient pressed "report spam". The address is suppressed for good.
- **Suppression (M2):** a per-workspace block on an address after a hard bounce, complaint, or opt-out. One workspace's suppressions never affect another.
- **Idempotency key (M2):** a value the caller sends in the `Idempotency-Key` header so that retrying the same request never sends or charges twice.
- **Sandbox Inbox (M3):** a dashboard inbox that catches mail sent with `lk_test_` keys. Every check runs, but nothing goes to SES and nothing is charged.

## Later versions

- **Blocklist (v2):** domains, throwaway-email providers, or abusive addresses refused before sending, set per workspace or for all of Lakio.
- **Unsubscribe (v2):** a recipient opting out of marketing mail, through a preferences page or a one-click link (RFC 8058). The contact record stays.
- **Campaign (v2):** one message sent to many contacts at once or on a schedule.
- **Workflow (v3):** an automatic series of steps started by an event, a schedule, or a person, such as "wait two days, then send".
