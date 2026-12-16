- **Status:** accepted
- **Last reviewed:** 2026-12-14
- **Owner:** Nebiyu
- **Implementation:** partial
- **Milestone:** M1

# Feature: Send Email (`mail`)

## What it does

Lets a developer's code send one email through Lakio's API with an API key, and check its status afterwards. An optional `Idempotency-Key` header makes a retry safe ([idempotency](idempotency.md)). The API checks the request, saves the email, and answers at once; the [delivery worker](delivery-worker.md) sends it through Amazon SES (or the local inbox stand-in) a moment later.

## Who can use it

| Caller | How they authenticate | Allowed |
| :--- | :--- | :--- |
| API client | `Authorization: Bearer lk_live_…` | Keys with `sending_access` or `full_access` ([ADR-0013](../../architecture/decisions/0013-api-key-lifecycle-scope-and-expiry.md)) |
| API client with `lk_test_` key | Same header | Refused with `403 TEST_KEY_NOT_SUPPORTED_YET` until the Sandbox Inbox (M3) |
| Dashboard user | — | Not this feature: the dashboard never sends through `/v1` |

## Needs (dependencies)

| From | What it needs | Why |
| :--- | :--- | :--- |
| `accounts` | The API key check and its workspace ([API keys](../accounts/api-keys.md#how-a-v1-request-is-checked)) | To know who is sending |
| `accounts` | The workspace's status | Live sending needs `ACTIVE` ([workspaces](../accounts/workspaces.md)) |
| `mail` | No `to` address on the workspace's [suppression list](suppressions.md) ([ADR-0023](../../architecture/decisions/0023-per-workspace-suppression-list.md)) | Never mail an address that bounced, complained, or was blocked by hand |
| `mail` | A sending domain in `VERIFIED` or `DEGRADED` state ([ADR-0016](../../architecture/decisions/0016-sending-domain-states.md)) | You may only send from a domain you proved you own: exactly that name, in this workspace ([domains](domains.md)) |
| `billing` | Reserve quota for each recipient when the message is queued | M1 stub always allows; M4 replaces it with real quota (architecture rule 6) |

## Inputs

| Kind | Name | Example |
| :--- | :--- | :--- |
| HTTP request | `POST /v1/emails` | Below |
| HTTP header | `Idempotency-Key` (optional) | `order-1042-receipt`; rules in [idempotency](idempotency.md) |
| HTTP request | `GET /v1/emails/{id}` | Below |

Example request:

    POST /v1/emails
    Authorization: Bearer lk_live_…

    {
      "from": "AddisPay <otp@addispay.et>",
      "to": ["abebe@example.com"],
      "subject": "Your login code",
      "html": "<p>Your code is <b>482913</b></p>",
      "text": "Your code is 482913",
      "reply_to": "support@addispay.et"
    }

| Field | Rules |
| :--- | :--- |
| `from` | Required. `address` or `Name <address>`; the address's domain must be the workspace's sending domain |
| `to` | Required. One address, or a list of 1–50 |
| `subject` | Required. 1–998 characters, no line breaks |
| `html`, `text` | At least one required; together at most 1 MB |
| `reply_to` | Optional. One address |
| Anything else | Refused (`400`), so a field Lakio does not support yet, such as `cc`, is never silently dropped |

No field may contain a line break where it becomes an email header (`from`, `to`, `subject`, `reply_to`). This blocks "header injection", where a crafted value adds hidden recipients.

## Outputs

| Kind | What | Example |
| :--- | :--- | :--- |
| HTTP response | `202 Accepted` with the new id | Below |
| Data written | One `Message` row in `queued` | Stream `transactional` |
| Background job | `send_message(workspace_id, message_id)` on the `send` queue, queued only after the save commits | [delivery worker](delivery-worker.md) |
| Data written, with a key | One `IdempotencyKey` row, in the same transaction as the message | A retry replays the first answer ([idempotency](idempotency.md)) |

Example response (`202`):

    { "id": "8c0b6f2e-…", "status": "queued" }

Example status check (`GET /v1/emails/8c0b6f2e-…`, `200`):

    {
      "id": "8c0b6f2e-…",
      "status": "sent",
      "from": "AddisPay <otp@addispay.et>",
      "to": ["abebe@example.com"],
      "subject": "Your login code",
      "created_at": "2026-12-08T09:14:02Z",
      "sent_at": "2026-12-08T09:14:03Z",
      "error": null
    }

The body (`html`, `text`) is not returned: it may hold login codes, and the caller already has it.

## Data it owns

| Table | Important fields | Notes |
| :--- | :--- | :--- |
| `Message` | workspace, the API key that sent it, stream (`transactional`), from (name and address), to (list), reply-to, subject, html, text, status, SES message id, error code and text, created / sent times | Workspace-scoped; every read goes through `for_workspace()` |

## State changes

| From | To | Triggered by |
| :--- | :--- | :--- |
| — | `queued` | `POST /v1/emails` accepted |
| `queued` | `sending` | The worker claims it |
| `sending` | `sent` | SES (or the local inbox) accepted it |
| `queued` or `sending` | `failed` | The worker could not send it; `error` says why |
| `sending`, `sent`, or `failed` | `delivered`, `bounced`, or `complained` | Amazon's report about the email ([SES feedback](ses-feedback.md)) |
| `delivered` | `bounced` or `complained` | A stronger report arrives later |
| `bounced` | `complained` | A stronger report arrives later |

Every other move is refused: status never moves backwards, and a late or repeated update changes nothing (it is logged, not an error). Amazon's outcomes are ranked delivered < bounced < complained, so in any arrival order the most serious outcome stays; for an email to several addresses, the message shows the most serious outcome among them. Amazon's report overrides `failed`, because after a timeout Amazon may have taken the email after all. Each move is one conditional database update, so two updates at once cannot both win ([ADR-0021](../../architecture/decisions/0021-message-status-machine.md)).

## Failure cases

| What goes wrong | What the caller sees | What the system does |
| :--- | :--- | :--- |
| Bad, revoked, or expired key | `401 INVALID_API_KEY` | Nothing written |
| Request over 18 MB | `413 REQUEST_TOO_LARGE` | Refused before the body is read; the exact 1 MB body and 10 MB [attachment](attachments.md) rules apply after |
| `lk_test_` key (send or status check) | `403 TEST_KEY_NOT_SUPPORTED_YET` | Nothing written |
| Key has neither `sending_access` nor `full_access` | `403 INSUFFICIENT_SCOPE` | Nothing written |
| Workspace `SANDBOX` or `PENDING_REVIEW` | `403 WORKSPACE_NOT_ACTIVE` ("submit your workspace for review to send live") | Nothing written |
| Workspace `SUSPENDED` or `ARCHIVED` | `403 WORKSPACE_DISABLED` | Nothing written |
| `from` domain not the workspace's, or not verified | `403 DOMAIN_NOT_VERIFIED` | Nothing written |
| A `to` address is on the workspace's [suppression list](suppressions.md) | `422 RECIPIENT_SUPPRESSED` naming each one and why | Nothing written; the `Idempotency-Key` stays unused |
| Missing, malformed, or unsupported field, line break in a header field, too big | `400 VALIDATION_ERROR` with each field's problem | Nothing written |
| Malformed `Idempotency-Key` | `400 VALIDATION_ERROR` naming `Idempotency-Key` | Nothing written |
| `Idempotency-Key` already used for a different request | `422 IDEMPOTENCY_KEY_MISMATCH` | Nothing written or sent |
| `Idempotency-Key` of a request still saving after 5 seconds | `409 IDEMPOTENCY_REQUEST_IN_PROGRESS` | Nothing written; retry shortly |
| `GET` for an id from another workspace, or unknown | `404 NOT_FOUND` | Reveals nothing |

A `SUSPENDED` or `ARCHIVED` workspace can still check the status of its past emails; only sending is blocked.

The domain rule applies everywhere, local stand-in mode included; locally, [Domains](domains.md) fakes Amazon so a domain verifies at once.

## Security and tenancy

- Only the API key plane reaches `/v1`; a dashboard session cookie is ignored there ([two auth planes](../../development/concepts.md#foundations-m0)).
- The workspace comes from the key, never from the request body. Every lookup is workspace-scoped, and another workspace's message is a `404`, never a `403`.
- The worker re-checks the workspace and domain before sending, so a workspace paused after the request still does not send.
- Header fields are checked for line breaks before saving. The HTML is stored exactly as sent and shown only in the dashboard Logs page, inside a locked frame and never to `VIEWER` ([logs](logs.md)).
- Logs never contain the email body.
- Status changes go through one workspace-scoped function; a move with another workspace's id finds nothing, and a late, repeated, or forged update cannot move a message backwards (security review 2026-12-11, checklist C "status only moves forward": no problems found; signature checks on Amazon's reports come with SES feedback).
- Security checklist sections A (API keys), B (tenancy), and C (background jobs) apply ([security guidelines](../../development/security-guidelines.md)).

## How it works (concepts)

- **Saving and queuing:** the message is saved in one [database transaction](../../development/concepts.md#sending-m1), and the send job is queued only [after the commit](../../development/concepts.md#sending-m1), so a failed save never sends a ghost email ([ADR-0006](../../architecture/decisions/0006-background-jobs.md)).
- **Answer first, send later:** a [background job](../../development/concepts.md#sending-m1) does the slow part, so the customer's code gets its answer in milliseconds even when Amazon is slow.
- **`202 Accepted`** means "Lakio has it and will send it", not "delivered". The status check shows progress.

## Decisions and rejected alternatives

| Decision | Why | Rejected alternatives | Record |
| :--- | :--- | :--- | :--- |
| Store the HTML as sent; the worker builds the email | Keeps the request fast and the build in one place | Build at request time | `EM-3` |
| Every M1 message is `transactional` | Marketing arrives in v2 with its own rules | A caller-chosen stream | [versions](../../product/versions.md) |
| Send the job only after the save | No ghost emails; the database is the truth | Queue first, save second | [ADR-0006](../../architecture/decisions/0006-background-jobs.md) |
| Live send needs an `ACTIVE` workspace | New workspaces are vetted before reaching real inboxes | Allow `SANDBOX` to send live | [ADR-0008](../../architecture/decisions/0008-workspace-ownership-and-lifecycle.md) |
| Refuse `lk_test_` keys until M3 | Nobody thinks a test email went somewhere | Send test mail live; silently drop it | Owner, 2026-12-06 |
| Up to 50 recipients in `to`; `cc`/`bcc` in M2 | Amazon's per-message limit | No limit; `cc`/`bcc` now | Owner, 2026-12-06 |
| `html` plus `text` at most 1 MB | Ample for transactional mail; files go in [attachments](attachments.md) | Amazon's 40 MB raw limit | Owner, 2026-12-06 |
| Answer `202` with the id and `queued` | Honest: accepted, not yet sent | `200 OK` as if already sent | Owner, 2026-12-06 |
| Status only moves forward; stronger Amazon outcome wins; most serious outcome across addresses (M2) | A late report can never hide a bounce or complaint | First outcome final; last report wins; per-address status now | [ADR-0021](../../architecture/decisions/0021-message-status-machine.md) |
| A retry with the same `Idempotency-Key` replays the first answer (M2) | The customer's code learns the email id it missed; never sends twice | `409` on every repeat (Plunk) | [ADR-0020](../../architecture/decisions/0020-idempotency-replays-the-original-response.md) |

## Tests that prove it

- [x] A valid request saves one `queued` message and returns `202` with its id
- [x] The send job is queued only after the commit, and not at all when the save fails (`WK-6`)
- [x] A request over 18 MB is refused unread; 1 MB of Amharic text still fits after JSON escaping
- [x] Each failure case above returns its code and writes nothing
- [x] A line break in `from`, `to`, `subject`, or `reply_to` is refused
- [x] A key from workspace A cannot read workspace B's message (`404`)
- [x] A `from` domain belonging to another workspace is refused
- [x] The status check never returns the body
- [x] Every status move follows the table above; backward, repeated, and out-of-order moves change nothing; two moves at once cannot both win; the worker never overwrites an earlier Amazon report
- [x] Retries with an `Idempotency-Key` never send twice ([idempotency tests](idempotency.md#tests-that-prove-it))

## Known gaps

- `cc`/`bcc` are not supported yet. [Attachments](attachments.md), [batch sends](batch-send.md), and retries of SES errors are built (M2).
- Rate limits arrive in M5.

## Where the code is

- Model: [`backend/apps/mail/models/message.py`](../../../backend/apps/mail/models/message.py) (read-only in Django Admin; bodies are never shown there)
- `/v1` API key check: [`backend/apps/mail/features/sending/authentication.py`](../../../backend/apps/mail/features/sending/authentication.py), using `authenticate_api_key()` from the accounts facade
- Endpoints, request checks, and send rules: [`backend/apps/mail/features/sending/`](../../../backend/apps/mail/features/sending/) (`views.py`, `serializers.py`, `services.py`, `selectors.py`, `idempotency.py` for retries, and `status.py`, the only place a status changes)
- `/v1` routes: [`backend/apps/mail/urls.py`](../../../backend/apps/mail/urls.py)
- Tests: [`backend/apps/mail/tests/test_send_email.py`](../../../backend/apps/mail/tests/test_send_email.py), [`test_status_machine.py`](../../../backend/apps/mail/tests/test_status_machine.py), and the rest of [`backend/apps/mail/tests/`](../../../backend/apps/mail/tests/)

## Related

- [Batch send](batch-send.md) (up to 100 emails per request), [delivery worker](delivery-worker.md), [idempotency](idempotency.md), [SES feedback](ses-feedback.md), [suppressions](suppressions.md)
- [API keys](../accounts/api-keys.md), [workspaces](../accounts/workspaces.md)
- [ADR-0006](../../architecture/decisions/0006-background-jobs.md), [ADR-0016](../../architecture/decisions/0016-sending-domain-states.md)
- [M1 milestone](../../roadmap/m1-first-email.md)
