- **Status:** accepted
- **Last reviewed:** 2026-12-06
- **Owner:** Nebiyu

# ADR-0006: Celery and Redis Background Job Architecture

- **Status:** Accepted (decided 2026-12-06 with `WK-0`, `WK-1`, `WK-7`, `IN-3`)
- **Date:** 2026-11-27

## Context

Email sending, SES/SNS feedback ingestion, domain verification polling, campaign batching, and workflow delays cannot execute safely inside synchronous HTTP requests. In Plunk ([`backend-architecture.md`](../../research/plunk/backend-architecture.md), [`authorization-and-tenancy.md`](../../research/plunk/workflows/authorization-and-tenancy.md)), BullMQ separates HTTP acceptance from SES delivery and uses durable database status columns paired with repeatable sweep jobs so Redis restarts or dropped timers do not silently drop scheduled messages.

Plunk also revealed risks we must avoid: relying on unguarded Redis cache reads for auth/disabled state (`wrapRedis` failing 500 on outage) and delaying Redis cache invalidation when a project is suspended.

## Decision

Use **Celery + Redis** for asynchronous task execution and **Celery Beat** for periodic sweeps:

- **Explicit tenant task arguments:** Every tenant-scoped Celery task signature carries `(workspace_id, object_id)` explicitly. Inside the task body, re-query the record through `for_workspace(workspace_id)` and verify `workspace.status == ACTIVE` (and `!workspace.is_disabled`) directly against PostgreSQL before performing external SES I/O (never rely on Redis caches for tenant authorization or pause enforcement).
- **Post-commit enqueueing + crash recovery:** Enqueue Celery tasks inside `transaction.on_commit(...)` hooks so workers never pick up uncommitted database IDs and rolled-back transactions never dispatch ghost emails. Because `on_commit()` alone does not guarantee broker publication if the web process crashes *after* commit and *before* Redis publish, every asynchronous delivery workflow must persist a durable PostgreSQL status row (`PENDING` / `SCHEDULED`) paired with idempotent Celery Beat recovery sweeps (and an optional persisted transactional outbox table if `mail` sending requires zero-lag guaranteed dispatch in Task 4/6).
- **Durable truth + self-healing sweeps:** Treat PostgreSQL status rows (`Message.status`, `scheduled_for`, `Campaign.status`) as the authoritative source of truth for recovery sweeps if Redis loses volatile queue state or a post-commit publish fails.
- **Three queues (`WK-1`):** `send` (outgoing email), `feedback` (SES delivery reports), and `maintenance` (sweeps and cleanup). Campaigns get their own queue in v2 so bulk mail never delays API mail.
- **Crash safety:** tasks are acknowledged only after they finish (`acks_late`, with `reject_on_worker_lost`), so a worker that dies mid-task hands the job back to the queue. Every task is therefore safe to run twice.
- **Two-speed recovery sweep (`WK-7`):** Celery Beat re-queues messages left in `queued` too long. API (transactional) emails are re-queued after about one minute, because login codes and 2FA codes expire; campaign, workflow, and scheduled emails (v2+) after about five minutes. The sweep ships with M2's maintenance sweeps. A full outbox table is added only if the sweep proves too slow.
- **No double sends:** a worker claims a message with a conditional update (`queued` → `sending` only if it is still `queued`). A job that loses the race does nothing. Plunk uses the same guard (`plunk/apps/api/src/jobs/email-processor.ts:120-133`).
- **One Redis, never evicting (`IN-3`):** Redis's eviction policy applies to the whole instance, so a cache that may drop keys and a broker that must not cannot share one policy. Lakio runs one Redis with `maxmemory-policy noeviction` and append-only persistence; broker and Django cache use separate Redis databases, and every cache entry has an expiry. Split into two instances only if memory pressure appears.
- **Remaining details:** concurrency, dead-letter handling, and SES timeout reconciliation are decided in M2 (`WK-2` and later).

## Consequences

- **Positive:** Prevents race conditions on uncommitted transactions, makes Celery workers resilient to stale cache state and Redis restarts, and guarantees tenant isolation across async code paths.
- **Negative:** Enqueue-after-commit adds slight structural discipline in service layers and tests (`pytest` `django_capture_on_commit_callbacks`).
- **Neutral:** Shares Redis with Django cache/throttling, so operational configuration must isolate broker persistence/eviction policies cleanly (to be finalized in infrastructure docs).

## Alternatives Considered

- **Synchronous HTTP SES calls:** Rejected due to API latency, connection timeouts, and inability to respect SES per-second quotas or retry transient failures cleanly.
- **Redis-cached tenant pause flags inside workers:** Rejected to avoid `60s` enforcement gaps seen in Plunk when suspending abusive senders.

## Links to Affected Docs

- [`../../product/open-questions-and-risks.md`](../../product/open-questions-and-risks.md) (`WK-*`, `EM-*`)
- [`../../roadmap/m1-first-email.md`](../../roadmap/m1-first-email.md)
- [`0005-tenancy-model.md`](0005-tenancy-model.md)
