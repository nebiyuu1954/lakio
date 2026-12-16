- **Status:** accepted
- **Last reviewed:** 2026-12-14
- **Owner:** Nebiyu
- **Implementation:** implemented
- **Milestone:** M2

# Feature: Batch Send (`mail`)

## What it does

`POST /v1/emails/batch` takes up to 100 emails in one request, such as receipts for many customers at once. Lakio checks every email first, then saves all of them, or none. One problem in any email refuses the whole batch, and the error names each problem by the email's position, so the developer fixes everything in one go. After that, each email travels exactly like a [single send](send-email.md).

## Who can use it

| Caller | How they authenticate | Allowed |
| :--- | :--- | :--- |
| API client | `lk_live_` key with `sending_access` or `full_access` | Yes, for an `ACTIVE` workspace ([ADR-0013](../../architecture/decisions/0013-api-key-lifecycle-scope-and-expiry.md)) |
| API client | `lk_test_` key | Refused until the Sandbox Inbox (M3), as for a single send |
| Dashboard user | — | No: the dashboard never sends through `/v1` |

## Needs (dependencies)

The same as a [single send](send-email.md#needs-dependencies): the API key and workspace state, verified [sending domains](domains.md), the [suppression list](suppressions.md), quota reservation, and the [delivery worker](delivery-worker.md).

## Inputs

| Kind | Name | Example |
| :--- | :--- | :--- |
| HTTP request | `POST /v1/emails/batch` | See below |
| HTTP header | `Idempotency-Key` (optional) | One key covers the whole batch ([idempotency](idempotency.md)) |

    { "emails": [
        { "from": "AddisPay <receipts@addispay.et>", "to": ["abebe@example.com"],
          "subject": "Receipt #1041", "text": "Thank you for your order." },
        { "from": "AddisPay <receipts@addispay.et>", "to": ["sara@example.com"],
          "subject": "Receipt #1042", "html": "<p>Thank you for your order.</p>" } ] }

Limits:

- **1 to 100 emails.** Each follows the single-send rules: up to 50 recipients, a 1 MB body, no unknown fields. [Attachments](attachments.md) are refused in a batch.
- **The whole request is at most 10 MB.** Anything larger is refused before it is read.

## Outputs

| Kind | What | Example |
| :--- | :--- | :--- |
| HTTP response | `202 Accepted`, one entry per email, in the order sent | See below |
| Data written | One `queued` message per email, all in one database step | — |
| Calls to other features | `billing`: one quota reservation per email | — |
| Background jobs | One send job per email, queued after the save commits | — |

    { "data": [ { "id": "8c0b6f2e-…", "status": "queued" },
                { "id": "1f0c4a77-…", "status": "queued" } ] }

## Data it owns

None of its own: it writes the same `Message` rows as a [single send](send-email.md#data-it-owns).

## Failure cases

Positions count from 0. Nothing is saved, sent, or charged in any of these cases, and an `Idempotency-Key` stays unused.

| What goes wrong | What the caller sees |
| :--- | :--- |
| Any email is invalid | `400 VALIDATION_ERROR`, `details.emails` keyed by position: `{ "emails": { "6": { "to": ["…"] } } }` |
| Empty list, more than 100 emails, or an unknown top-level field | `400 VALIDATION_ERROR` |
| Over 10 MB | `413 REQUEST_TOO_LARGE` |
| A sender domain is not verified for this workspace | `403 DOMAIN_NOT_VERIFIED`, `details.emails`: `{ "1": "unknown.et" }` |
| A recipient is on the suppression list | `422 RECIPIENT_SUPPRESSED`, `details.suppressed`: `[{ "index": 2, "email": "…", "reason": "bounce" }]` |
| Key, scope, or workspace problem | The same answers as a single send (`401`, `403`) |
| `Idempotency-Key` reused for a different batch | `422 IDEMPOTENCY_KEY_MISMATCH` |

## Security and tenancy

- The same API key plane, scope, and workspace checks as a single send; every domain and suppression lookup is scoped to the key's workspace.
- **Limits before work:** the request size is checked before it is read, and the email count before any email is checked ([security guidelines](../../development/security-guidelines.md)).
- A batch multiplies one request into 100 sends. The shared sending speed limit ([ADR-0026](../../architecture/decisions/0026-send-retries-and-shared-rate-limit.md)) keeps Amazon safe; per-customer request limits arrive in M5 (architecture rule 9).

## How it works (concepts)

All-or-nothing keeps a batch easy to retry: the developer either got 100 ids or none, so a retry with the same `Idempotency-Key` can never send half a batch twice. Checking every email before saving any lets the error list every problem at once. All emails are saved in one [transaction](../../development/concepts.md), and their jobs are queued only after it commits.

## Decisions and rejected alternatives

| Decision | Why | Rejected alternatives | Record |
| :--- | :--- | :--- | :--- |
| One problem refuses the whole batch, naming each problem by position | Predictable and safe to retry; Resend's default | Send the good ones and report each result (Postmark) | `EM-10` |
| 100 emails, 10 MB per request | Fits 100 HTML receipts; newsletters belong to campaigns (v2) | 3 MB, like a single send | `EM-10` |
| Body `{ "emails": [...] }` | Room for batch-wide options later | A bare list (Resend) | `EM-10` |
| One `Idempotency-Key` for the whole batch | Matches all-or-nothing | A key per email | [ADR-0020](../../architecture/decisions/0020-idempotency-replays-the-original-response.md) |

Plunk has no batch endpoint; its single send takes a list of recipients and sends one email to each (`plunk/apps/api/src/controllers/Actions.ts:204-206`).

## Tests that prove it

- [x] A batch saves every email in order for the key's workspace, answers each id in order, and queues each job only after the save commits
- [x] Quota is reserved for every recipient of every email
- [x] One invalid email refuses the whole batch and names each bad email by position; nothing is saved
- [x] An unverified sender domain or a blocked recipient refuses the whole batch, naming positions; another workspace's block does not count
- [x] A failure while saving saves nothing
- [x] Empty, missing, non-list, and unknown-field bodies are refused; 100 emails are allowed and 101 are not; each email keeps the 1 MB body limit; a request over 10 MB is refused before it is read
- [x] Test keys, keys without a sending scope, inactive workspaces, and missing keys get the single-send answers
- [x] One `Idempotency-Key` covers the batch: a retry replays the answer and sends nothing, a different batch is refused, and a refused batch leaves the key unused
- [x] The single send and status check still work beside the batch route

## Where the code is

- Endpoint: [`backend/apps/mail/features/sending/views.py`](../../../backend/apps/mail/features/sending/views.py) (`EmailBatchView`); route in [`urls.py`](../../../backend/apps/mail/features/sending/urls.py)
- Request shape: [`backend/apps/mail/features/sending/serializers.py`](../../../backend/apps/mail/features/sending/serializers.py) (`SendBatchSerializer`)
- Checks and the all-or-nothing save: [`backend/apps/mail/features/sending/services.py`](../../../backend/apps/mail/features/sending/services.py) (`create_messages`)
- Tests: [`backend/apps/mail/tests/test_batch_send.py`](../../../backend/apps/mail/tests/test_batch_send.py)

## Related

- [Send email](send-email.md), [idempotency](idempotency.md), [delivery worker](delivery-worker.md), [suppressions](suppressions.md)
- [M2 milestone](../../roadmap/m2-reliable-delivery.md)
