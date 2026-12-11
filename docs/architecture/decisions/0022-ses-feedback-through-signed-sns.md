- **Status:** accepted
- **Last reviewed:** 2026-12-11
- **Owner:** Nebiyu

# ADR-0022: SES Feedback Through Signed SNS Messages

- **Status:** Accepted (decides `EM-1` and `EM-12`; owner, 2026-12-11; architecture rule 8)
- **Date:** 2026-12-11

## Context

Amazon SES reports what happened to each email (delivered, bounced, complained) by publishing events to Amazon SNS. SNS then calls a web address. That address is open to the internet, so anyone could post a fake "this email bounced". Architecture rule 8 requires signature checks and replay limits on incoming provider webhooks. SNS delivers each message at least once, in no promised order, and retries when the answer is a server error.

How others handle it:

- **Plunk** checks the SNS signature, with the certificate fetched only from an Amazon SNS host (`plunk/apps/api/src/services/SecurityService.ts:235-269`). It also checks that the topic belongs to its own AWS account (`plunk/apps/api/src/controllers/Webhooks.ts:183-194`), and confirms subscriptions only through an Amazon SNS link (`Webhooks.ts:197-246`). It applies the report during the request (`Webhooks.ts:170-760`). It has no age limit and no check for repeated SNS messages. Soft bounces are recorded but neither mark the email bounced nor unsubscribe the contact; a bounce of unknown type is treated as a hard bounce (`Webhooks.ts:598-670`). Mailbox-simulator sends are flagged and kept out of reputation alerts (`Webhooks.ts:467-474`).
- **The industry standard** (Amazon's "Verifying the signatures of Amazon SNS messages", Stripe and GitHub webhooks): verify the signature, accept only your own sender, reject old messages, ignore repeats by message id, answer quickly, and do the work in the background.

## Decision

1. **Direct, then background (`EM-1`).** SNS posts to `POST /webhooks/ses/`. Lakio checks the message, saves it raw as a report, answers `200` at once, and a job on the `feedback` queue ([ADR-0006](0006-background-jobs.md)) applies it. No Amazon SQS queue in v1.
2. **Four checks before anything is saved,** cheapest first:
   1. **Lakio's own topic:** the topic must be in the `AWS_SNS_TOPIC_ARNS` setting. If the setting is empty, every report is refused.
   2. **Fresh:** published less than 1 hour ago, and at most 5 minutes in the future.
   3. **Amazon's signature:** versions 1 and 2. The certificate is fetched only over HTTPS from an `sns.<region>.amazonaws.com` host, with no redirects, and is cached for a day.
   4. **Once only:** SNS's message id is unique in the reports table; a repeat is answered `200` and does nothing.
3. **Subscriptions are confirmed automatically,** but only after all checks pass and only through Amazon's own SNS link.
4. **Matching a report to a message:** first by Lakio's message-id tag on the send, then by Amazon's message id. If the two disagree, the report is ignored. This is the one lookup not scoped to a workspace, because the report names a message, not a workspace. The workspace always comes from Lakio's own message row, and every write after that is scoped to it. Addresses the message was not sent to are ignored.
5. **What each report does:**

   | Report | Timeline event | Status move |
   | :--- | :--- | :--- |
   | Delivery | `delivered`, one per address | `delivered` |
   | Bounce, `Permanent`, `Undetermined`, or unknown type | `bounced`, with Amazon's reason | `bounced` |
   | Bounce, `Transient` (`EM-12`) | `soft_bounced` | None: it may work tomorrow |
   | Complaint | `complained` | `complained` |
   | Anything else (open, click, delay) | None | None |

   Status moves follow [ADR-0021](0021-message-status-machine.md).
6. **The timeline** is a per-address event table, scoped to the workspace. Events for addresses at Amazon's mailbox simulator are flagged `simulated`, so reputation rates (M5) never count them.
7. **Sends carry an SES configuration set** (`AWS_SES_CONFIGURATION_SET`) whose event destination is the SNS topic. Without it, no reports are produced.

## Consequences

- **Positive:** a forged, foreign, old, or repeated report changes nothing. Amazon gets a quick answer, so a slow database never makes it retry or drop reports. Raw reports are kept, so a processing bug can be fixed and the reports applied again.
- **Negative:** a report Lakio receives while it is down for more than SNS's retry window is lost (SQS would keep it). Raw reports need pruning (sweeps, `WK-4`). A saved report whose job never runs waits for the sweep that re-queues stuck work.
- **Security:** the endpoint is outside both auth planes; Amazon's signature is the authentication. The only outgoing fetches go to Amazon SNS hosts over HTTPS, with no redirects, which blocks server-side request forgery. A report cannot choose its workspace.

## Alternatives Considered

- **Amazon SQS queue:** deferred; more AWS setup and cost, and useful only in large bounce storms.
- **Apply during the request (Plunk):** rejected; slow work in the request makes SNS retry and duplicate.
- **Signature and topic only (Plunk):** rejected; rule 8 asks for replay limits.
- **Topic check by AWS account lookup (Plunk):** rejected; an explicit list of topics is simpler and needs no AWS call per report.
- **Every bounce marks `bounced`:** rejected; a full mailbox would block an address that works tomorrow.

## Links to Affected Docs

- [`../../features/mail/ses-feedback.md`](../../features/mail/ses-feedback.md)
- [`../../features/mail/send-email.md`](../../features/mail/send-email.md)
- [`../../product/open-questions-and-risks.md`](../../product/open-questions-and-risks.md) (`EM-1`, `EM-12`)
