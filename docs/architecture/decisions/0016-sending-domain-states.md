- **Status:** accepted
- **Last reviewed:** 2026-12-08
- **Owner:** Nebiyu

# ADR-0016: Sending Domain States

- **Status:** Accepted (decides `DM-1`; extended by [ADR-0018](0018-sending-domain-ownership-and-removal.md) on 2026-12-08: M1 also checks `PENDING` domains in the background)
- **Date:** 2026-12-06

## Context

A customer must prove they own a domain before Lakio sends from it: they add DKIM, SPF, and DMARC records to their DNS, and Amazon SES checks them. Records can also disappear later, for example when a customer changes DNS provider.

SES reports a domain's DKIM status as `NOT_STARTED`, `PENDING`, `SUCCESS`, `TEMPORARY_FAILURE` (a record that was found is now missing; SES keeps checking for 72 hours), or `FAILED`. (The exact timing of these statuses comes from memory of the SES documentation; confirm it against the SES docs when `domains.md` is written.)

Plunk keeps a single `verified` yes/no flag per domain (`plunk/packages/db/prisma/schema.prisma:125`). Its verification job flips the flag both ways (`plunk/apps/api/src/jobs/domain-verification.ts:109`) and warns the project when a verified domain becomes unverified (`domain-verification.ts:157`), at which point sending from it stops at once.

For Lakio's customers most mail is login codes and receipts, so a short DNS slip that stops all sending is costly.

## Decision

A `Domain` has one of four states, mirroring SES:

| State | Meaning | May send? |
| :--- | :--- | :--- |
| `PENDING` | Added; records not yet found | No |
| `VERIFIED` | SES confirmed the records | Yes |
| `DEGRADED` | Was verified, a record is now missing (SES `TEMPORARY_FAILURE`) | Yes, and the workspace is warned |
| `FAILED` | Never verified, or SES gave up (`FAILED`) | No |

- The send API and the worker both check the domain's state in PostgreSQL; the worker re-checks it just before calling SES ([ADR-0006](0006-background-jobs.md)).
- A `DEGRADED` domain returns to `VERIFIED` when the record comes back, or moves to `FAILED` when SES gives up.
- M1 checks state when the customer presses "verify". The daily drift check that detects `DEGRADED` without a button press, and the workspace warning, ship in M5.

## Consequences

- **Positive:** a brief DNS mistake does not stop a customer's login codes; states map one-to-one to what SES reports, so there is no translation guesswork.
- **Negative:** one more state to test and show in the dashboard; a `DEGRADED` domain may send with weaker authentication for up to 72 hours.

## Alternatives Considered

- **Yes/no flag like Plunk:** rejected; any DNS slip stops all sending immediately.
- **Three states without `DEGRADED`:** rejected for the same reason, and it hides SES's own grace period.

## Links to Affected Docs

- [`../../product/open-questions-and-risks.md`](../../product/open-questions-and-risks.md) (`DM-1`)
- [`../../roadmap/m1-first-email.md`](../../roadmap/m1-first-email.md)
- [`../../roadmap/m5-ops-and-abuse.md`](../../roadmap/m5-ops-and-abuse.md)
