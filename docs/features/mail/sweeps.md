- **Status:** accepted
- **Last reviewed:** 2026-12-14
- **Owner:** Nebiyu
- **Implementation:** implemented
- **Milestone:** M2

# Feature: Maintenance Sweeps (`mail`)

## What it does

Timed background jobs that repair and tidy the mail system on their own. They re-queue emails and Amazon reports whose job was lost, settle emails a crashed worker left half-sent, delete expired retry keys, and erase old email content. Nobody calls them; Celery beat starts them on a timer ([ADR-0025](../../architecture/decisions/0025-maintenance-sweeps-and-retention.md)).

## Who can use it

| Caller | How they authenticate | Allowed |
| :--- | :--- | :--- |
| Celery beat | Runs inside Lakio | Starts every job on its timer |
| People, API clients | — | No: there is no endpoint |

## Needs (dependencies)

| From | What it needs | Why |
| :--- | :--- | :--- |
| `mail` | The [delivery worker](delivery-worker.md), the [status machine](send-email.md#state-changes), [SES feedback](ses-feedback.md) jobs | What the sweeps re-queue or move |
| `billing` | Quota release | A message given up on returns its quota |
| Infrastructure | Celery beat running beside the workers ([local setup](../../development/local-setup.md)) | Nothing runs on time without it |

## Inputs

| Kind | Name | Schedule |
| :--- | :--- | :--- |
| Timed job | `mail.sweep_stuck_queued` | Every minute |
| Timed job | `mail.sweep_stuck_sending` | Every minute |
| Timed job | `mail.sweep_unprocessed_reports` | Every minute |
| Timed job | `mail.sweep_expired_idempotency_keys` | Hourly |
| Timed job | `mail.sweep_retention` | Daily at 02:30 UTC |

All run on the `maintenance` queue, so they never delay sending.

## Outputs

| Kind | What | Example |
| :--- | :--- | :--- |
| Jobs queued | Send jobs for emails in `queued` over 1 minute; report jobs for reports unprocessed over 2 minutes (within a day) | — |
| Data changed | Email in `sending` over 10 minutes → `failed`, `error_code: SEND_OUTCOME_UNKNOWN`, quota released | See below |
| Data changed | Emails older than 90 days: `html` and `text` emptied, `body_erased_at` set; their [attachment](attachments.md) files deleted, names and sizes kept | — |
| Data deleted | `Idempotency-Key` records past expiry; raw Amazon reports older than 30 days | — |
| Logs | A warning whenever something was stuck, with counts | `Re-queued 3 stuck queued message(s)` |

An email settled by the `sending` sweep, as the Logs page sees it:

    { "status": "failed", "error_code": "SEND_OUTCOME_UNKNOWN",
      "error_message": "Sending stopped before Lakio learned whether Amazon accepted the email. It was not sent again, so it cannot arrive twice." }

## Data it owns

| Table | Important fields | Notes |
| :--- | :--- | :--- |
| `Message` (owned by [send email](send-email.md)) | `body_erased_at` | Set when the content was erased; an email may then have no body |

## State changes

| From | To | Triggered by |
| :--- | :--- | :--- |
| `sending` (over 10 minutes) | `failed` (`SEND_OUTCOME_UNKNOWN`) | The `sending` sweep, through the status machine. Retries finish within about 2.5 minutes ([ADR-0026](../../architecture/decisions/0026-send-retries-and-shared-rate-limit.md)), so a waiting retry is not taken for a stuck email |
| `failed` | `delivered` / `bounced` / `complained` | Amazon's later report, if Amazon did accept it ([ADR-0021](../../architecture/decisions/0021-message-status-machine.md)) |

## Failure cases

| What goes wrong | What happens |
| :--- | :--- |
| Workers down for a while | Stuck emails are re-queued at most once a minute each, 500 per run, until the workers return |
| A sweep runs twice at once | Guarded updates and self-guarding jobs make the second copy do nothing harmful |
| A report keeps failing | Retried every minute for a day, then left (and deleted after 30 days) |
| Celery beat not running | Nothing is repaired or tidied; sends still work |

## Security and tenancy

- Sweeps scan all workspaces to find work, as system maintenance, but act on one row at a time with that row's own `workspace_id`; they never use one tenant's data for another.
- A re-queued email goes through every worker check again: workspace state, domain, and the suppression list.
- Erasing content reduces the personal data Lakio holds ([security guidelines](../../development/security-guidelines.md), risk `R5`). Logs record counts, never addresses or content.

## How it works (concepts)

PostgreSQL is the truth; Redis only carries jobs ([ADR-0006](../../architecture/decisions/0006-background-jobs.md)). So each sweep asks the database "what should have happened by now and didn't?" and repairs only that. Each re-queued email gets a fresh `updated_at`, which is how the sweep knows it already acted this minute. Work is done in small batches so the database stays fast for sends and the dashboard.

## Decisions and rejected alternatives

| Decision | Why | Rejected alternatives | Record |
| :--- | :--- | :--- | :--- |
| Stuck `sending` becomes `failed: outcome unknown`, never re-sent | A login code must never arrive twice; Amazon's report can still correct it | Send again; wait for `EM-7` | [ADR-0025](../../architecture/decisions/0025-maintenance-sweeps-and-retention.md), `WK-8` |
| Content erased after 90 days | Same as Plunk; long enough to debug a complaint | 30 days; 7 days | ADR-0025, `DX-3` |
| Email records kept | Customers keep their full history | 1 year; 90 days | ADR-0025 |
| Raw Amazon reports deleted after 30 days | Their useful part is in the timeline | Keep them | ADR-0025 |

## Tests that prove it

- [x] An email in `queued` over 1 minute is re-queued once per minute, with its own workspace; fresh and other statuses are left; runs are capped
- [x] An email in `sending` over 10 minutes becomes `failed` (`SEND_OUTCOME_UNKNOWN`), its quota is released, and it is never re-sent; Amazon can still report it delivered afterwards
- [x] Reports unprocessed for over 2 minutes are re-queued; fresh, processed, and day-old ones are not
- [x] Expired `Idempotency-Key` records are deleted; live ones stay
- [x] Content older than 90 days is erased in small batches while the record and timeline stay; a second run does nothing; records are never deleted
- [x] Raw reports older than 30 days are deleted and their timeline rows stay
- [x] The Logs page says when content was erased; the database still refuses an email with no body unless it was erased
- [x] Every sweep is on the timer and runs on the `maintenance` queue

## Where the code is

- Sweep rules: [`backend/apps/mail/features/sweeps/services.py`](../../../backend/apps/mail/features/sweeps/services.py)
- Jobs: [`backend/apps/mail/features/sweeps/tasks.py`](../../../backend/apps/mail/features/sweeps/tasks.py); timer in [`backend/config/settings/base.py`](../../../backend/config/settings/base.py) (`CELERY_BEAT_SCHEDULE`)
- Tests: [`backend/apps/mail/tests/test_sweeps.py`](../../../backend/apps/mail/tests/test_sweeps.py)

## Related

- [ADR-0025](../../architecture/decisions/0025-maintenance-sweeps-and-retention.md), [ADR-0006](../../architecture/decisions/0006-background-jobs.md)
- [Delivery worker](delivery-worker.md), [SES feedback](ses-feedback.md), [idempotency](idempotency.md), [logs](logs.md)
- [M2 milestone](../../roadmap/m2-reliable-delivery.md)
