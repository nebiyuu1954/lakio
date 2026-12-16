- **Status:** accepted
- **Last reviewed:** 2026-12-14
- **Owner:** Nebiyu

# ADR-0026: Send Retries and One Shared Sending Speed Limit

- **Status:** Accepted (decides `EM-7` and `WK-2`; owner, 2026-12-14)
- **Date:** 2026-12-14

## Context

Until now the [delivery worker](../../features/mail/delivery-worker.md) failed an email on any error from Amazon. Amazon sometimes answers "too busy" or has a short outage, and an email that would have gone through a few seconds later was lost. The risk runs the other way too. If a connection drops after Amazon may already have taken the email, sending again can deliver a login code twice.

Amazon also limits how fast one account may send, in recipients per second. Lakio runs several workers, so they must share one allowance.

How others handle it:

- **Plunk** queues email jobs with three attempts and growing waits (`plunk/apps/api/src/services/QueueService.ts:49-58`), but marks the email failed before re-throwing, so the retry finds it failed and stops (`plunk/apps/api/src/jobs/email-processor.ts:400-416`). In practice it never retries.
- **Plunk's speed limit** reads Amazon's maximum send rate, falls back to a setting or 14 per second (`email-processor.ts:50-76`), and gives its queue a shared "at most N per second" limiter (`email-processor.ts:435-438`).
- **The industry standard** retries only errors that happened before the provider took the request, with growing waits, and turns off the SDK's own hidden retries so the application alone decides.

## Decision

1. **Every error from the transport is one of three kinds:**

   | Kind | Examples | What happens |
   | :--- | :--- | :--- |
   | Retry | "Too many requests", any Amazon 5xx, the connection never opened, Lakio's own speed limit stayed full | Try again |
   | Permanent | Rejected email, account paused, daily quota used up | `failed` with Amazon's reason; never retried |
   | Unknown | Read timeout or dropped connection after the request went out | `failed` with `SEND_OUTCOME_UNKNOWN`; never retried, so a login code cannot arrive twice. Amazon's report corrects it if Amazon did take it ([ADR-0021](0021-message-status-machine.md)) |

2. **Retries (`EM-7`):** at most four tries. The waits before tries 2, 3, and 4 are 5 seconds, 30 seconds, and 2 minutes, about 2.5 minutes in all, so a login code still arrives while it is useful. After the fourth try the email is `failed`, the error says how many tries were made, and the quota is released.
3. **Amazon's toolkit never retries on its own.** Its built-in retries would also retry the "unknown" case, so they are switched off; Lakio's rules alone decide.
4. **No double sends:** the email stays in `sending` between tries. Each try is claimed with a counter (`send_attempts`): a retry job runs only if the counter still matches the try it was scheduled after. Two copies of one retry, or a stale first-try job, find nothing to do. Every try re-checks the workspace, the domain, and the suppression list.
5. **One shared speed limit (`WK-2`):** before each try the worker asks a limiter shared by all workers, through Redis. The limiter allows at most the account's rate of recipients in each clock second. An email with more recipients than one second allows goes alone in an empty second. A worker waits up to 10 seconds for room; after that, the try counts as a retry.
6. **Where the rate comes from:** Amazon's account settings, asked every 10 minutes, so it rises by itself when Amazon raises it. If Amazon cannot be asked, the setting `AWS_SES_SEND_RATE_FALLBACK` is used (default 1 per second, Amazon's starting limit), and Amazon is asked again after a minute. Mailpit, used in local development, has no limit.

Per-customer speed limits wait for M5 (architecture rule 9).

## Consequences

- **Positive:** short Amazon outages and throttling no longer lose email. Lakio never sends faster than Amazon allows, however many workers run. No error path can send one email twice.
- **Negative:** an email whose outcome is unknown and that Amazon never got must be sent again by the customer's app. The window limiter can let up to twice the rate through across a second boundary; Amazon tolerates short bursts, and a "too busy" answer is retried anyway. If Redis loses a scheduled retry, the [sweep](0025-maintenance-sweeps-and-retention.md) marks the email `SEND_OUTCOME_UNKNOWN` after 10 minutes, even though it was certainly not sent.
