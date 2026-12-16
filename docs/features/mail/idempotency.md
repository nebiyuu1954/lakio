- **Status:** accepted
- **Last reviewed:** 2026-12-14
- **Owner:** Nebiyu
- **Implementation:** implemented
- **Milestone:** M2

# Feature: Idempotency (`mail`)

## What it does

Makes `POST /v1/emails` safe to retry. A developer adds an `Idempotency-Key` header with a value of their choosing (an order number, a random id). If their code never got Lakio's answer and sends the same request again with the same key, Lakio does not send a second email: it answers with the first answer again, so the code still learns the email's id.

## Who can use it

| Caller | How they authenticate | Allowed |
| :--- | :--- | :--- |
| API client | `Authorization: Bearer lk_live_…` | Anyone allowed to [send](send-email.md#who-can-use-it); the header is optional |
| Dashboard user | — | Not this feature |

## Needs (dependencies)

| From | What it needs | Why |
| :--- | :--- | :--- |
| `accounts` | The workspace of the API key | Keys are remembered per workspace |
| `mail` | The [send email](send-email.md) checks and save step | The remembered answer is saved in the same step as the message |

## Inputs

| Kind | Name | Example |
| :--- | :--- | :--- |
| HTTP header on `POST /v1/emails` | `Idempotency-Key` | `Idempotency-Key: order-1042-receipt` |
| HTTP header on `POST /v1/emails/batch` | `Idempotency-Key`, one for the whole batch | `Idempotency-Key: receipts-2026-12-14` ([batch send](batch-send.md)) |

The key is 1–255 printable characters (letters, digits, spaces, and punctuation; no line breaks or non-Latin letters).

## Outputs

| Kind | What | Example |
| :--- | :--- | :--- |
| HTTP response, first request | The normal `202` answer | `{ "id": "8c0b6f2e-…", "status": "queued" }` |
| HTTP response, retry | The first answer again, same status code, plus the header `Idempotent-Replayed: true` | `{ "id": "8c0b6f2e-…", "status": "queued" }` |
| Data written, first request only | One `IdempotencyKey` row, saved together with the `Message` | Below |

The replay repeats the first answer exactly, even if the email has been sent since; the status check (`GET /v1/emails/{id}`) shows the current status.

## Data it owns

| Table | Important fields | Notes |
| :--- | :--- | :--- |
| `IdempotencyKey` | workspace, key, request fingerprint (a one-way hash of the path and body), answer status code, answer body, the message it created, created and expiry times | Unique per workspace and key; never holds the email body |

## State changes

A key has no states of its own: a row exists only once its request succeeded.

| Situation | What happens |
| :--- | :--- |
| No row for this workspace and key | The request runs; the row is saved with the message |
| Row exists, same fingerprint, not expired | The saved answer is replayed |
| Row exists, different fingerprint, not expired | Refused with `422` |
| Row exists but expired (older than 24 hours) | Treated as a new key: the old row is replaced |

## Failure cases

| What goes wrong | What the caller sees | What the system does |
| :--- | :--- | :--- |
| Key empty, longer than 255, or has non-printable characters | `400 VALIDATION_ERROR` naming `Idempotency-Key` | Nothing written |
| Same key, different path or body | `422 IDEMPOTENCY_KEY_MISMATCH` | Nothing written or sent |
| The first request with this key is still saving after 5 seconds | `409 IDEMPOTENCY_REQUEST_IN_PROGRESS` | Nothing written; retry shortly |
| The request fails a send check (`400`, `403`, `413`) | That error, as without a key | Nothing remembered; the key can be used again once the request is fixed |
| Lakio crashes before the save finishes | A `5xx` or no answer | Nothing remembered and no message saved, so a retry is safe |

## Security and tenancy

- Keys are unique per workspace: the same key in two workspaces never meets, and one workspace can never see or replay another's answer (security checklist B).
- The workspace comes from the API key, never from the request.
- The answer saved for replay holds only the id and status; the email body is never stored here, and the fingerprint cannot be turned back into the body.
- Checks run before anything is remembered, so a key cannot be used to skip a check: a replay only ever repeats an answer the full checks produced.
- A long or strange key is refused before it reaches the database.
- A revoked key or a paused workspace is refused before any replay, because every send check runs first.

**Security review, 2026-12-10** (checklists B, C, and D of the [security guidelines](../../development/security-guidelines.md)): no problems found. Checked: keys from another workspace never match (test); the replay cannot skip a check; nothing secret is stored; the key is claimed in PostgreSQL before the send job is queued; quota and key commit together. Hardening noted for M5: a workspace sending many identical requests at once can hold a server worker for up to 5 seconds each; per-workspace rate limits (M5) cap this.

## How it works (concepts)

- **[Idempotency](../../development/concepts.md#sending-m1):** the same request twice has the same effect as once.
- **One transaction for the message and the key:** the message, its quota reservation, and the remembered answer are saved in one [database transaction](../../development/concepts.md#sending-m1). Either all exist or none does, so Lakio can never remember a key for an email it did not save, or save an email whose key it forgot.
- **Two identical requests at the same moment:** the database allows only one row per workspace and key. The second request waits for the first to finish saving, then finds its row and replays its answer. Exactly one email is saved and sent.
- **Fingerprint:** a short one-way summary of the path and body. Two requests with the same content always have the same fingerprint, whatever the order of their fields.

## Decisions and rejected alternatives

| Decision | Why | Rejected alternatives | Record |
| :--- | :--- | :--- | :--- |
| Replay the first answer for 24 hours | The customer's code learns the email id it missed | `409` on every repeat (Plunk) | [ADR-0020](../../architecture/decisions/0020-idempotency-replays-the-original-response.md) |
| Same key, different request: `422` | Surfaces a customer bug instead of silently not sending | Replay anyway | ADR-0020 |
| Save the key with the message, in one transaction | No key without a message, no message without a key | Claim first, send second (Plunk) | ADR-0020 |
| Keys per workspace, in PostgreSQL | Tenant isolation and a durable record (rules 1 and 3) | Global keys; Redis | ADR-0020 |
| Header optional | Simple clients keep working | Required | ADR-0020 |
| Tests capture after-commit callbacks | Proves jobs wait for the save | Celery "run immediately" mode | `WK-6` |

## Tests that prove it

- [x] A request with a key saves one message, one remembered key, and queues one send job
- [x] A retry with the same key and body returns the same id and status code with `Idempotent-Replayed: true`, saves nothing, and queues no job
- [x] The same body with fields in a different order counts as the same request
- [x] The same key with a different body is refused with `422` and saves nothing
- [x] Two identical requests at the same moment save and send exactly one email, and both get the same id
- [x] An expired key is treated as new and sends again
- [x] A request refused by a check (bad field, unverified domain) remembers nothing; the fixed request with the same key then sends
- [x] Two workspaces can use the same key independently
- [x] An empty, too-long, or non-printable key is refused with `400`
- [x] A request without the header behaves exactly as before

## Known gaps

- Old rows are deleted by the maintenance sweep (`WK-4`, [M2](../../roadmap/m2-reliable-delivery.md)); until then they stay, harmlessly, after they expire.
- Batch send (M2) uses the same rules when it is built.

## Where the code is

- Model: [`backend/apps/mail/models/idempotency_key.py`](../../../backend/apps/mail/models/idempotency_key.py)
- Rules (key check, fingerprint, replay, mismatch): [`backend/apps/mail/features/sending/idempotency.py`](../../../backend/apps/mail/features/sending/idempotency.py), used by `views.py` and `services.py` beside it
- Tests: [`backend/apps/mail/tests/test_idempotency.py`](../../../backend/apps/mail/tests/test_idempotency.py)

## Related

- [Send email](send-email.md), [delivery worker](delivery-worker.md)
- [ADR-0020](../../architecture/decisions/0020-idempotency-replays-the-original-response.md), [ADR-0006](../../architecture/decisions/0006-background-jobs.md)
- [M2 milestone](../../roadmap/m2-reliable-delivery.md)
