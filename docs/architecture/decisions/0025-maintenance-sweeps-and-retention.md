- **Status:** accepted
- **Last reviewed:** 2026-12-14
- **Owner:** Nebiyu

# ADR-0025: Maintenance Sweeps and Data Retention

- **Status:** Accepted (decides `WK-4` and `WK-8`, and the body part of `DX-3`; owner, 2026-12-14)
- **Date:** 2026-12-14

## Context

[ADR-0006](0006-background-jobs.md) made PostgreSQL the source of truth and promised timed "sweeps" that repair what Redis or a crashed worker loses. [WK-7](../../product/open-questions-and-risks.md#m1-first-email) set the first one: API emails stuck in `queued` are re-queued after about a minute. M2's other features left more to tidy: expired `Idempotency-Key` records ([ADR-0020](0020-idempotency-replays-the-original-response.md)), Amazon reports whose job never ran ([ADR-0022](0022-ses-feedback-through-signed-sns.md)), and emails whose content holds login codes and personal data (risk `R5`).

One case had no answer yet: a worker that dies while handing an email to Amazon leaves it in `sending`, and Lakio cannot tell whether Amazon accepted it.

How others handle it:

- **Plunk** runs timed jobs: it clears email bodies after 90 days and keeps the email rows (`plunk/apps/api/src/jobs/email-body-cleanup-processor.ts:22`), deletes API request logs after 30 days (`api-request-cleanup-processor.ts:17`), deletes expired idempotency keys (`idempotency-key-cleanup-processor.ts`), and re-queues overdue scheduled emails (`scheduled-email-sweep-processor.ts`). Each works in batches of 1,000 to 10,000 rows with short pauses, so the database stays responsive.
- **The industry standard** is the same pattern: small idempotent batch jobs, and content kept for a limited time while delivery records stay longer.

## Decision

Five timed jobs on the `maintenance` queue, run by Celery beat:

| Job | When | What it does |
| :--- | :--- | :--- |
| Stuck in `queued` | Every minute | Re-queues the send job of an email waiting over 1 minute, at most once per minute per email (`WK-7`) |
| Stuck in `sending` (`WK-8`) | Every minute | After 10 minutes, marks the email `failed` with `SEND_OUTCOME_UNKNOWN` and releases its quota. **Never sends it again**, so a login code cannot arrive twice. If Amazon did accept it, Amazon's report later moves it on from `failed` ([ADR-0021](0021-message-status-machine.md)) |
| Unprocessed Amazon reports | Every minute | Re-queues a report not applied 2 minutes after it arrived. Reports still failing after a day are left for a person |
| Expired retry keys | Hourly | Deletes `Idempotency-Key` records past their 24 hours |
| Retention | Daily, 02:30 UTC | Erases the content (HTML and text) of emails older than **90 days**; the record, timeline, and subject stay. Deletes raw Amazon reports older than 30 days; the timeline rows made from them stay. **Email records are kept** |

Rules every job follows:

1. **Safe to repeat:** each job changes rows only with guarded updates, or queues jobs that guard themselves, so two copies running at once do no harm.
2. **Small batches:** at most 1,000 rows per statement and 500 re-queues per run, so a backlog is worked off over several runs without slowing sends.
3. **One workspace at a time:** jobs look across all workspaces to find work, but each action uses that row's own `workspace_id` (architecture rule 1).

Stale quota reservations wait for M4, when credits exist (`BL-3`).

## Consequences

- **Positive:** a lost job, a crashed worker, or a Redis restart no longer leaves an email or a report stuck; tables stop growing without limit; content with personal data is not held forever.
- **Negative:** an email stuck in `sending` whose outcome is unknown is not retried; if Amazon never got it, the customer's app must send it again. Email records (addresses, subjects, timelines) grow without limit until a records retention rule is added; `R5` stays open until the data protection duties are confirmed.
