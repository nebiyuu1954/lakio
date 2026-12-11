- **Status:** accepted
- **Last reviewed:** 2026-12-11
- **Owner:** Nebiyu
- **Implementation:** implemented
- **Milestone:** M1

# Feature: Delivery Worker (`mail`)

## What it does

The background job that takes a `queued` message from the [send API](send-email.md), builds the real email, and hands it to Amazon SES, or to the local inbox stand-in while Lakio has no AWS account. It records the result on the message.

## Who can use it

| Caller | How they authenticate | Allowed |
| :--- | :--- | :--- |
| Send API | Queues the job after saving a message | Yes |
| M2 recovery sweep | Re-queues messages stuck in `queued` | Yes, from M2 |
| People | — | No: nobody calls the worker directly |

## Needs (dependencies)

| From | What it needs | Why |
| :--- | :--- | :--- |
| `accounts` | The workspace's status, read fresh from PostgreSQL | A workspace paused after the request must not send (`WK-5`) |
| `mail` | The sending domain's state ([ADR-0016](../../architecture/decisions/0016-sending-domain-states.md)) | Only `VERIFIED` and `DEGRADED` domains of the message's workspace send ([domains](domains.md)) |
| `billing` | Commit or release the quota the send API reserved | M1 stub does nothing; M4 makes it real (architecture rule 6) |
| Settings | `MAIL_TRANSPORT`: `ses` or `mailpit` | Chooses where the email goes. Production refuses `mailpit` |
| Celery and Redis | The `send` queue ([ADR-0006](../../architecture/decisions/0006-background-jobs.md)) | Runs the job |

## Inputs

| Kind | Name | Example |
| :--- | :--- | :--- |
| Background job | `send_message` on the `send` queue | `{ "workspace_id": "3f1e…", "message_id": "8c0b6f2e-…" }` |

Only the two ids travel through Redis. The email itself stays in PostgreSQL, so nothing private sits in the queue.

## Outputs

| Kind | What | Example |
| :--- | :--- | :--- |
| Email sent | A standard email with an HTML part, a plain-text part, or both | To Amazon SES, or to Mailpit at `http://localhost:8025` |
| Data written | The message's status, SES message id, send time, or error | `sent`, `0102018c…` |
| SES tag | `lakio_message_id` on every SES send | Lets [SES feedback](ses-feedback.md) find the message |
| SES configuration set | `AWS_SES_CONFIGURATION_SET`, when set | Its event destination sends Amazon's reports to Lakio ([ADR-0022](../../architecture/decisions/0022-ses-feedback-through-signed-sns.md)) |

## Data it owns

None. It updates the `Message` rows owned by [Send Email](send-email.md#data-it-owns).

## How one job runs

1. **Load** the message through the workspace-scoped lookup, using both ids. If it does not exist in that workspace, stop.
2. **Claim it.** Change the status from `queued` to `sending` only if it is still `queued`, in one database step. If another worker got there first, stop quietly. This is what stops a double send when the same job runs twice ([ADR-0006](../../architecture/decisions/0006-background-jobs.md)).
3. **Re-check the workspace.** Not `ACTIVE` any more? Mark `failed` with `WORKSPACE_NOT_ACTIVE` and stop.
4. **Re-check the domain.** Not `VERIFIED` or `DEGRADED`? Mark `failed` with `DOMAIN_NOT_VERIFIED` and stop. Then **re-check the [suppression list](suppressions.md):** an address blocked since the request? Mark `failed` with `RECIPIENT_SUPPRESSED` and stop.
5. **Build the email:** sender, recipients, subject, reply-to, date, a unique message id, the hidden `X-Lakio-Message-Id` header, and the HTML and text parts. Names and subjects in Amharic or any other script are encoded the standard way.
6. **Send** it through the chosen transport.
7. **Record the result:** `sent` with Amazon's message id (empty in Mailpit mode), and billing commits the reserved quota; or `failed` with the error, and billing releases it.

Example of a message after a successful send:

    {
      "id": "8c0b6f2e-…",
      "status": "sent",
      "ses_message_id": "0102018c5e2f…",
      "sent_at": "2026-12-08T09:14:03Z",
      "error": null
    }

After a failure:

    {
      "id": "8c0b6f2e-…",
      "status": "failed",
      "ses_message_id": null,
      "error": { "code": "SES_REJECTED", "message": "Email address is not verified." }
    }

## State changes

| From | To | Triggered by |
| :--- | :--- | :--- |
| `queued` | `sending` | Step 2, the claim |
| `sending` | `sent` | SES or Mailpit accepted the email |
| `sending` | `failed` | Steps 3–4 refused it, or the transport returned an error |

Every change goes through the status machine ([ADR-0021](../../architecture/decisions/0021-message-status-machine.md)): if an Amazon report already moved the message on (for example to `bounced`), the worker's `sent` is ignored, and the send still counts against quota.

## Failure cases

| What goes wrong | What the caller sees | What the system does |
| :--- | :--- | :--- |
| Message already claimed or not found | Nothing | Job ends quietly |
| Workspace paused or domain lost after the request | Status `failed`, code `WORKSPACE_NOT_ACTIVE` or `DOMAIN_NOT_VERIFIED` | Nothing sent |
| A recipient was blocked after the request was accepted | Status `failed`, code `RECIPIENT_SUPPRESSED` | Nothing sent; quota given back ([suppressions](suppressions.md)) |
| SES refuses the email | Status `failed`, code `SES_REJECTED` with Amazon's reason | Logged without the body |
| SES slow, throttling, or unreachable | Status `failed`, code `TRANSPORT_ERROR` | M2 adds safe retries (`EM-7`) |
| Worker crashes mid-job | Message stays in `queued` or `sending` | Redis re-delivers the job (crash-safe settings). A message stuck in `sending` is a known gap until M2 |

## Security and tenancy

- The job carries the workspace id and loads the message through the workspace-scoped lookup, so a wrong id pair finds nothing ([tenancy](../../development/concepts.md#foundations-m0)).
- Workspace and domain are re-checked right before sending, because the state may have changed since the request.
- Only ids pass through Redis. Logs never contain the body or the recipient list; the AWS and HTTP libraries are pinned to `WARNING` because at `DEBUG` they would log whole requests.
- Production cannot be pointed at Mailpit: the settings refuse to start.
- AWS credentials come from the environment only, never from code or the database.
- Security checklist sections B and C apply ([security guidelines](../../development/security-guidelines.md)).

## How it works (concepts)

- **Crash-safe jobs:** a job is removed from Redis only after it finishes, and a crashed worker's job goes back on the queue ([background jobs](../../development/concepts.md#sending-m1)).
- **The claim:** "change it only if it is still `queued`" makes running the same job twice harmless. Plunk does the same check before sending.
- **Stand-ins:** in tests, a fake Amazon (moto) answers in memory. In development, Mailpit catches every email in a local inbox. Same code path, different last step.

## Decisions and rejected alternatives

| Decision | Why | Rejected alternatives | Record |
| :--- | :--- | :--- | :--- |
| Three queues; this job uses `send` | OTP mail never waits behind slow work | One queue for everything | `WK-1`, [ADR-0006](../../architecture/decisions/0006-background-jobs.md) |
| The worker builds the full email and sends it raw | One builder for all mail; attachments and custom headers later | SES's simple send that builds it for us | `EM-3`, `EM-4` |
| Conditional claim before sending | Duplicate jobs never double-send | Trust the queue to deliver once | [ADR-0006](../../architecture/decisions/0006-background-jobs.md) |
| moto for tests, Mailpit for development | Work continues before the AWS account exists | Wait for AWS; mock every call by hand | `IN-8` |
| Add a `failed` status | A message the worker gives up on has an honest final state, so the M2 sweep never retries it forever | Leave it in `sending` | `WK-3` |
| No retries in M1 | Safe retries need the M2 rules | Retry everything now | `EM-7`, owner 2026-12-06 |
| A hidden `X-Lakio-Message-Id` header on every email | Support can match a recipient's complaint to our record | Rely on the SES tag only | Owner, 2026-12-06 |

## Tests that prove it

- [x] A `queued` message becomes `sent` with the fake Amazon's message id, and the SES call carries the `lakio_message_id` tag
- [x] Running the job twice sends once
- [x] A message from workspace A cannot be loaded with workspace B's id
- [x] A workspace paused after queuing ends `failed` and nothing is sent
- [x] An unverified domain ends `failed`, and so does a queued message whose domain was deleted
- [x] An SES error ends `failed` with the error recorded and no body or recipient in the logs, even at DEBUG level
- [x] The built email has the right sender, recipients, subject, and parts, and non-Latin names and subjects are encoded safely
- [x] Quota is committed on success and released on failure
- [x] The job is queued on the `send` queue only after the save commits, and not at all if it rolls back
- [x] In `mailpit` mode the email reaches the local inbox (manual check, 2026-12-06: `curl` to `POST /v1/emails`, status `sent` within two seconds, email shown in Mailpit)

## Known gaps

- No retries, no recovery sweep, no stuck-in-`sending` handling: M2 (`EM-7`).
- Bounces, complaints, and deliveries: M2.
- Priority between API mail and later campaign mail: v2 adds those queues.
- A timeout after SES may already have accepted the email is recorded as `failed`; M2 settles it from SES events (`EM-7`).

## Where the code is

- Send job: [`backend/apps/mail/features/sending/tasks.py`](../../../backend/apps/mail/features/sending/tasks.py)
- Email builder and the SES and Mailpit transports: [`backend/apps/mail/features/sending/delivery.py`](../../../backend/apps/mail/features/sending/delivery.py)
- Queueing after commit and the quota reservation: [`backend/apps/mail/features/sending/services.py`](../../../backend/apps/mail/features/sending/services.py)
- Queues, routing, and logging limits: [`backend/config/settings/base.py`](../../../backend/config/settings/base.py)
- Billing stub: [`backend/apps/billing/facade.py`](../../../backend/apps/billing/facade.py)
- Tests: [`backend/apps/mail/tests/test_delivery_worker.py`](../../../backend/apps/mail/tests/test_delivery_worker.py)

## Related

- [Send Email](send-email.md)
- [ADR-0006](../../architecture/decisions/0006-background-jobs.md), [ADR-0016](../../architecture/decisions/0016-sending-domain-states.md)
- [Local setup](../../development/local-setup.md)
- [M1 milestone](../../roadmap/m1-first-email.md)
