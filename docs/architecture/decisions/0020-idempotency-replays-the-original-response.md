- **Status:** accepted
- **Last reviewed:** 2026-12-10
- **Owner:** Nebiyu

# ADR-0020: Idempotency Replays the Original Response

- **Status:** Accepted (decides `EM-9`; owner, 2026-12-10)
- **Date:** 2026-12-10

## Context

Architecture rule 3 says a retried send must never send twice. A customer's code that loses the answer to `POST /v1/emails` (a dropped mobile connection, a timeout) cannot tell whether Lakio got the email, so it retries. With an `Idempotency-Key` header, Lakio must recognise the retry. The open question was what the retry gets back.

How others handle it:

- **Plunk** claims the key by inserting a row before the handler runs; the unique rule on (project, key) decides a race between two retries (`plunk/apps/api/src/middleware/idempotency.ts:43-81`, table at `plunk/packages/db/prisma/schema.prisma:713-737`). Every repeat gets `409 IDEMPOTENCY_KEY_REUSED`, never the original answer. The claim is dropped after a `4xx` answer and kept after `2xx` and `5xx` (`idempotency.ts:83-91`). Keys last 24 hours (`plunk/apps/api/src/app/constants.ts:153`), and an hourly job deletes expired ones (`plunk/apps/api/src/jobs/idempotency-key-cleanup-processor.ts`).
- **Stripe** (the industry standard) saves the first answer and returns it again, status code included, for any retry with the same key within 24 hours. A retry whose parameters differ from the first is refused. A request that failed its checks before running saves nothing, so the key can be used again ([Stripe: idempotent requests](https://docs.stripe.com/api/idempotent_requests)).

Plunk's `409` stops the double send, but the customer's code never learns the email id it missed, which is exactly what the flaky-retry case needs.

## Decision

1. **Replay the original answer.** A retry with the same `Idempotency-Key` within 24 hours gets the first request's status code and body again (the same email id), with the header `Idempotent-Replayed: true`. Nothing new is saved or sent.
2. **Same key, different request: refused.** The request (path and body) is fingerprinted; a retry with a different fingerprint gets `422 IDEMPOTENCY_KEY_MISMATCH` and sends nothing.
3. **Scoped to the workspace.** Keys are unique per workspace, never global, so two customers can use the same key without meeting (architecture rules 1 and 3).
4. **Durable and atomic.** The remembered request lives in PostgreSQL. It is saved in the same database transaction as the message, so either both exist or neither does. A second identical request that arrives while the first is still saving waits for it, then gets the replay. If it would wait more than 5 seconds it gets `409 IDEMPOTENCY_REQUEST_IN_PROGRESS` and may retry.
5. **Mistakes do not use up the key.** Requests refused by a check (bad field, wrong domain, inactive workspace) save nothing, so the customer can fix the request and retry with the same key. A crash before the save also saves nothing, and since no message exists either, a retry is safe.
6. **24 hours, then the key is free.** An expired key is treated as new. Deleting old rows is a maintenance sweep (`WK-4`); correctness never depends on it.
7. **The header is optional,** as at Stripe and Plunk. Keys are 1–255 printable characters.

## Consequences

- **Positive:** retries are safe and the customer always learns the email id; customer bugs (one key reused for different emails) show up as errors instead of silently missing emails. Saving with the message closes the gap Plunk has, where a crash between claim and send keeps a key for nothing.
- **Negative:** a table that grows with every keyed request until the sweep exists; a second identical request briefly waits for the first.
- **Security:** keys never cross workspaces; the remembered answer holds only the id and status, never the email body; the fingerprint is a one-way hash.

## Alternatives Considered

- **`409` on every repeat, like Plunk:** rejected; the customer's code cannot recover the email id.
- **Replay without checking the body:** rejected; it hides a customer bug and a different email silently never goes out.
- **Claim the key in a separate step before the send, like Plunk:** rejected; a crash between the two leaves a key with no message, and the claim's clean-up depends on code running after the answer.
- **Remember keys in Redis:** rejected; rule 3 requires a durable, database-backed record.
- **A required header:** rejected; it would break simple clients that never retry.

## Links to Affected Docs

- [`../../features/mail/idempotency.md`](../../features/mail/idempotency.md)
- [`../../features/mail/send-email.md`](../../features/mail/send-email.md)
- [`../../product/open-questions-and-risks.md`](../../product/open-questions-and-risks.md) (`EM-9`)
