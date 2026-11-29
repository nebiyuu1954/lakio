- **Status:** accepted
- **Last reviewed:** 2026-11-29
- **Owner:** unassigned

# Domain Glossary

Canonical terminology used across specifications, models, APIs, and code.

## Plunk-to-Project Vocabulary Mapping

| Plunk Term | Our Term | Why We Renamed |
| :--- | :--- | :--- |
| `Project` | `Workspace` | Aligns with standard SaaS multi-tenant team boundaries and avoids colliding with Django project naming |
| `Email` (database row) | `Message` | Separates a tracked message record from an email address string or external mail protocol concept |
| `Event` | `EmailEvent` | Prevents ambiguity against audit events (`AuditEvent`) and domain/trigger events |

## Core Definitions

- **Workspace:** The isolated tenant boundary that owns domains, contacts, messages, templates, API keys, and billing balances.
- **Workspace status:** The five-state lifecycle of a `Workspace` (`SANDBOX`, `PENDING_REVIEW`, `ACTIVE`, `SUSPENDED`, `ARCHIVED`) governing whether live AWS SES sends, Sandbox Inbox sends, and state-changing writes are permitted.
- **Sandbox Inbox:** A dashboard-only test inbox capturing rendered messages sent with `lk_test_` API keys (`is_sandbox=True`) without calling AWS SES or spending paid quota.
- **Stream:** Classification separating `transactional` traffic (OTPs, receipts; ignores marketing opt-outs and disables tracking pixels by default) from `marketing` broadcasts.
- **ApiKey environment:** Whether a developer API key targets `LIVE` production delivery (`lk_live_`) or `TEST` Sandbox Inbox capture (`lk_test_`).
- **Idempotency key:** A client-supplied `Idempotency-Key` header persisted in PostgreSQL (`24h` window) so retried requests never double-send or double-charge.
- **Message:** The persistent database record representing a single outbound (or inbound) email and its delivery status lifecycle.
- **EmailEvent:** A recorded behavioral, system, or SES/SNS webhook event associated with a contact or message (such as delivery, open, click, bounce, or custom tracked action).
- **Send:** The API or internal application operation that validates an email request, persists a queued `Message`, reserves quota, and enqueues delivery work.
- **Accept:** Synchronous acknowledgment by our HTTP API or SMTP relay that a send request passed validation and was queued (distinct from downstream delivery), or Amazon SES returning a `MessageId`.
- **Deliver:** Downstream confirmation from the recipient mail server (reported via SES/SNS `Delivery`) that the message was accepted for the destination mailbox.
- **Bounce (soft):** A temporary delivery failure (for example, full mailbox or transient server busy) that may succeed on retry.
- **Bounce (hard):** A permanent delivery failure (for example, nonexistent address or rejected domain) that triggers immediate per-tenant suppression.
- **Complaint:** A spam report filed by a recipient through their mailbox provider feedback loop, triggering permanent per-tenant suppression.
- **Suppression:** A per-workspace rule blocking future marketing or disallowed sends to an address after a hard bounce, complaint, or manual opt-out.
- **Blocklist:** A workspace-level or platform-level list of disallowed domains, disposable providers, or abusive addresses blocked prior to sending.
- **Unsubscribe:** An explicit recipient opt-out (via preference center or RFC 8058 one-click link) stopping marketing messages while keeping the contact record intact.
- **Campaign:** A scheduled or immediate one-to-many broadcast targeted at a workspace segment, filtered audience, or all subscribed contacts.
- **Workflow:** An automated multi-step sequence triggered by an event, manual trigger, or schedule that executes actions such as delayed sends or conditional branches.
- **API key scope:** A permission claim attached to a hashed workspace API key (such as `full_access` or `sending_access`) limiting which API surfaces the key can call.
- **Role permission:** A capability granted to a human `WorkspaceMembership` role (`Owner`, `Admin`, `Developer`, `Accountant`, or `Viewer`) governing dashboard and workspace actions.
