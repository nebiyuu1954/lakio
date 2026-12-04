- **Status:** planned
- **Last reviewed:** 2026-12-04
- **Owner:** Nebiyu
- **Implementation:** design

> **Placeholder (`[PLACEHOLDER]`):** Detailed Celery worker architecture is deferred until Task 6. For foundational task safety rules (explicit `(workspace_id, object_id)` args, PostgreSQL re-checks, and `transaction.on_commit()`), see [ADR-0006](../../decisions/0006-background-jobs.md).

# Background Workers Architecture (`Celery + Redis`)

## Planned Scope

- Celery queue topology and traffic isolation (transactional vs. campaigns vs. workflows vs. maintenance sweeps)
- Worker concurrency, SES rate limiting, retry/backoff policies, and dead-letter handling
- Self-healing Celery Beat periodic sweeps (overdue scheduled messages, expired snoozes, stale locks, retention pruning, continuous DNS drift checks marking degraded domains)
- **Data Retention & Pruning Sweeps:** Scheduled cleanup of expired `IdempotencyKey` rows (`24h`), operational `ApiRequest` logs (`30d`), and aged `Message` HTML bodies (`90d`, keeping delivery metadata intact)
- Operational hooks for pausing an abusive workspace without dropping terminal state accounting

## Open Questions

1. **Queue topology & priority isolation:** How many distinct Celery queues do we need (`emails.transactional`, `emails.bulk`, `sweeps`, `billing`) so multi-tenant campaign bursts never starve high-priority OTP/password-reset traffic? *(Rationale: Plunk ran 19 BullMQ queues with numeric priority lanes; Celery performs better with dedicated queues and worker pools per SLA tier.)*
2. **SES rate limiting across distributed workers:** Should we coordinate global SES account quota across multiple Celery worker processes using a Redis token bucket, Celery `rate_limit`, or SQS-backed throttling? *(Rationale: Hard per-worker limits either under-utilize SES quota or exceed account send-rate ceilings as workers scale horizontally.)*
3. **Dead-letter queue (DLQ) & poison-pill handling:** Where do permanently failing tasks land after max retries, and how do we alert Sentry and transition `Message` / `Campaign` state so campaigns do not stall in `sending`? *(Rationale: Unhandled task exhaustion leaves campaigns hanging indefinitely unless terminal error hooks reconcile parent progress.)*
4. **Sweep schedules & Postgres partial indexes:** Which Celery Beat sweeps are essential in P0 (overdue scheduled emails, stalled quota reservations, SNS reconciliation) and what partial indexes keep idle sweeps cheap? *(Rationale: Redis restarts can drop delayed countdowns unless PostgreSQL state drives idempotent recovery sweeps.)*
5. **Per-tenant job cancellation & pause behavior:** When an Admin or abuse detector sets `workspace.is_disabled = True`, should workers simply short-circuit at job start using `for_workspace()`, or also actively purge queued Celery batches? *(Rationale: In-task PostgreSQL checks guarantee safety immediately, while active purging avoids wasting worker slots on huge paused campaigns.)*
6. **Transactional commit safety testing:** How will our `pytest` harness verify `transaction.on_commit()` dispatch reliably without skipping async validation in CI? *(Rationale: Incorrect `CELERY_TASK_ALWAYS_EAGER` test config can hide pre-commit race bugs that only manifest in production.)*

This document will be promoted to `draft` when: Task 6 (Celery queue topology, worker rates, and background-sweep design) is complete.
