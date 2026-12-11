- **Status:** accepted
- **Last reviewed:** 2026-12-11
- **Owner:** Nebiyu
- **Implementation:** implemented
- **Milestone:** M2

# Feature: SES Feedback (`mail`)

## What it does

After Amazon SES hands an email over, it reports later what happened to each address: delivered, bounced, or complained (marked as spam). Amazon sends these reports to Lakio through Amazon SNS. Lakio checks that each report is genuine, keeps a per-address timeline, and moves the email's status forward. Hard bounces and complaints add the address to the workspace's [suppression list](suppressions.md).

## Who can use it

| Caller | How they authenticate | Allowed |
| :--- | :--- | :--- |
| Amazon SNS | Amazon's signature on every message, from a topic in `AWS_SNS_TOPIC_ARNS` | `POST /webhooks/ses/` only |
| Anyone else | — | Refused |
| Members and API keys | — | Not this endpoint; the timeline appears on the dashboard Messages page (M2) |

## Needs (dependencies)

| From | What it needs | Why |
| :--- | :--- | :--- |
| AWS | An SES configuration set with an SNS event destination, an SNS topic, and an HTTPS subscription to `/webhooks/ses/` | Without them no reports are produced ([external track](../../roadmap/external-track.md)) |
| `mail` | Sends tagged with Lakio's message id and sent through the configuration set ([delivery worker](delivery-worker.md)) | To match a report to its message |
| `mail` | The [status machine](send-email.md#state-changes) | Reports only move status forward |

## Inputs

| Kind | Name | Example |
| :--- | :--- | :--- |
| HTTP request from SNS | `POST /webhooks/ses/` (JSON sent as `text/plain`) | Below |
| Background job | `process_ses_report(report_id)` on the `feedback` queue | Queued after the report is saved |

Example SNS message (shortened). `Message` holds Amazon's SES event as text:

    {
      "Type": "Notification",
      "MessageId": "6f1c…",
      "TopicArn": "arn:aws:sns:eu-west-1:123456789012:lakio-ses-events",
      "Timestamp": "2026-12-11T09:00:04.000Z",
      "SignatureVersion": "2",
      "Signature": "…",
      "SigningCertURL": "https://sns.eu-west-1.amazonaws.com/SimpleNotificationService-….pem",
      "Message": "{\"eventType\":\"Bounce\",\"bounce\":{\"bounceType\":\"Permanent\",\"bouncedRecipients\":[{\"emailAddress\":\"abebe@example.com\",\"diagnosticCode\":\"smtp; 550 5.1.1 user unknown\"}]},\"mail\":{\"messageId\":\"0102…\",\"tags\":{\"lakio_message_id\":[\"8c0b6f2e-…\"]}}}"
    }

## Outputs

| Kind | What | Example |
| :--- | :--- | :--- |
| HTTP response | `200` with `RECEIVED`, `DUPLICATE`, or `SUBSCRIPTION_CONFIRMED`; a refusal code otherwise | `{ "code": "RECEIVED", "message": "Accepted.", "details": {}, "request_id": "…" }` |
| Data written | One `SesReport` row; after the job, `MessageEvent` rows and a status move | `bounced` event for `abebe@example.com` |
| Calls to other features | The status machine; the [suppression list](suppressions.md) for hard bounces and complaints | `sent` → `bounced`; `abebe@example.com` blocked |

What each report does:

| Report | Timeline event | Status move |
| :--- | :--- | :--- |
| Delivery | `delivered`, one per address | `delivered` |
| Bounce, `Permanent`, `Undetermined`, or unknown type | `bounced`, with Amazon's reason | `bounced` |
| Bounce, `Transient` (mailbox full, out of office) | `soft_bounced` | None |
| Complaint | `complained` | `complained` |
| Open, click, delay, others | None | None |

## Data it owns

| Table | Important fields | Notes |
| :--- | :--- | :--- |
| `SesReport` | SNS message id (unique), topic, Amazon's event, published / received / processed times, outcome (`pending`, `applied`, `ignored`, `no_message`) | Not workspace-owned: the workspace is unknown until the report is matched. Staff only |
| `MessageEvent` | workspace, message, report, kind, address, Amazon's details (bounce type, server reply, complaint type), simulated, time | The message's timeline; workspace-scoped |

## State changes

A report moves the message through the [status machine](send-email.md#state-changes) only; `SesReport.outcome` goes from `pending` to one final value once its job runs.

## Failure cases

| What goes wrong | What SNS sees | What the system does |
| :--- | :--- | :--- |
| Not JSON, missing fields, unknown type, inner event not JSON | `400 MALFORMED` / `UNKNOWN_TYPE` | Nothing saved |
| Over 300 KB | `413 REQUEST_TOO_LARGE` | Refused unread |
| Topic not in `AWS_SNS_TOPIC_ARNS` (or the list is empty) | `403 UNTRUSTED_TOPIC` | Nothing saved or fetched |
| Older than 1 hour, or over 5 minutes in the future | `403 STALE` | Nothing saved |
| Certificate address not an Amazon SNS host over HTTPS | `403 UNTRUSTED_CERTIFICATE` | Nothing fetched |
| Bad or unknown signature | `403 BAD_SIGNATURE` | Nothing saved |
| Amazon unreachable while fetching its certificate | `503 AMAZON_UNREACHABLE` | SNS delivers it again later |
| Same SNS message again | `200 DUPLICATE` | Nothing new |
| Report matches no message, or the tag and Amazon's id disagree | `200` (already answered) | Outcome `no_message`; logged |
| Report names an address the message was not sent to | `200` | Outcome `ignored`; no event |

## Security and tenancy

- **Authentication is Amazon's signature**, plus the topic list, the 1-hour age limit, and the once-only rule (architecture rule 8). The endpoint ignores sessions and API keys.
- **No server-side request forgery:** the only addresses ever fetched are Amazon SNS hosts over HTTPS, on the default port, with no redirects, and only after the topic and age checks pass.
- **A report cannot pick a workspace.** The one unscoped lookup finds Lakio's own message; the workspace comes from that row, and every event and status write is scoped to it. Another workspace's messages are never touched (test).
- **Logs** record refusal codes and ids, never addresses or bodies. Raw reports hold Amazon's event, which includes addresses and the subject but never the body; they are staff-only and pruned by the sweeps (`WK-4`).
- **Security review, 2026-12-11** (checklist C, "SES/SNS events"; checklist D, "limits before work"): no problems found. The checklist also names the certificate's host and the expected topic and account: the topic check covers the account, because the topic name includes it.

## How it works (concepts)

- **[Signed provider messages](../../development/concepts.md#reliable-delivery-m2):** Amazon signs each message with its private key; Lakio checks it with Amazon's public certificate, fetched only from Amazon.
- **Answer first, apply later:** the endpoint only checks and saves; a [background job](../../development/concepts.md#sending-m1) does the work, queued [after the save commits](../../development/concepts.md#sending-m1).
- **Once only:** SNS may deliver the same report twice; the unique SNS message id stops a second save, and a job that runs twice adds nothing.
- **Mailbox simulator:** Amazon's test addresses (`…@simulator.amazonses.com`) produce real reports, flagged `simulated`, that never count toward reputation.

## Decisions and rejected alternatives

| Decision | Why | Rejected alternatives | Record |
| :--- | :--- | :--- | :--- |
| SNS posts to Lakio; a background job applies it | Quick answer; nothing lost if processing fails | Amazon SQS; apply in the request (Plunk) | [ADR-0022](../../architecture/decisions/0022-ses-feedback-through-signed-sns.md), `EM-1` |
| Topic list, 1-hour limit, signature, once-only | Rule 8: signature checks and replay limits | Signature and topic only (Plunk) | ADR-0022 |
| Soft bounce: timeline only; unclear bounce: real bounce | A full mailbox may work tomorrow; guessing safe | Every bounce is a bounce | ADR-0022, `EM-12` |
| Match by Lakio's tag, then Amazon's id; ignore disagreement | Works even if the worker stopped before saving Amazon's id | Amazon's id only | ADR-0022 |

## Tests that prove it

- [x] A genuine report (signature version 1 or 2) is saved and its job queued only after the commit
- [x] A tampered report, a report signed with another key, an unknown signature version: refused, nothing saved
- [x] Another topic, or no topics configured: refused before any fetch
- [x] Older than 1 hour or from the future: refused; 59 minutes old: accepted
- [x] A certificate address that is not exactly an Amazon SNS host over HTTPS is never fetched
- [x] The same report twice is saved and queued once
- [x] Malformed, too large, or non-`POST` requests are refused; Amazon unreachable answers `503`
- [x] A subscription is confirmed through Amazon's link, never for another topic
- [x] Delivery, hard, unclear, and soft bounces, and complaints write the right events and status moves
- [x] A late delivery after a bounce keeps `bounced`; applying a report twice adds nothing
- [x] An unknown message, a tag that disagrees with Amazon's id, or an address not on the message changes nothing
- [x] Events land in the message's own workspace and never touch another
- [x] Simulator addresses are flagged; a missing Amazon id is filled in
- [x] SES sends carry the configuration set when it is set

## Known gaps

- Re-queuing reports whose job never ran, and pruning old reports, belong to the sweeps (`WK-4`).
- Reports wait on AWS: the configuration set, topic, and subscription are set up on the [external track](../../roadmap/external-track.md).

## Where the code is

- Models: [`backend/apps/mail/models/ses_report.py`](../../../backend/apps/mail/models/ses_report.py), [`backend/apps/mail/models/message_event.py`](../../../backend/apps/mail/models/message_event.py)
- Checks: [`backend/apps/mail/features/sns_feedback/verification.py`](../../../backend/apps/mail/features/sns_feedback/verification.py)
- Endpoint, saving, applying, and job: [`backend/apps/mail/features/sns_feedback/`](../../../backend/apps/mail/features/sns_feedback/) (`views.py`, `services.py`, `tasks.py`, `urls.py`)
- Tests: [`backend/apps/mail/tests/test_ses_feedback.py`](../../../backend/apps/mail/tests/test_ses_feedback.py)

## Related

- [Send email](send-email.md), [delivery worker](delivery-worker.md)
- [ADR-0022](../../architecture/decisions/0022-ses-feedback-through-signed-sns.md), [ADR-0021](../../architecture/decisions/0021-message-status-machine.md), [ADR-0006](../../architecture/decisions/0006-background-jobs.md)
- [M2 milestone](../../roadmap/m2-reliable-delivery.md)
