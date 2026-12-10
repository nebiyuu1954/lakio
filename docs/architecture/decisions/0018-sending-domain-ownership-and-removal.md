- **Status:** accepted
- **Last reviewed:** 2026-12-09
- **Owner:** Nebiyu

# ADR-0018: Sending Domain Ownership, Roles, Removal, and Pending Checks

- **Status:** Accepted (decides `DM-2`, `DM-5`, `DM-6`, `DM-7`; extends [ADR-0016](0016-sending-domain-states.md); extended by [ADR-0019](0019-sending-domain-limits.md) on 2026-12-09: domain limits, and a squatter can renew a hold, so the 72-hour limit is not guaranteed)
- **Date:** 2026-12-08

## Context

Lakio sends for every workspace through **one** shared Amazon SES account. SES keeps one identity per domain name per account and region, with one set of DKIM records. So if two workspaces held the same name, one DNS proof would let both send as that domain.

How others handle it:

- **Plunk** lets a domain belong to one project only. Adding a name already linked elsewhere is refused (`plunk/apps/api/src/controllers/Domains.ts:62-83`), although its table is only unique per project (`plunk/packages/db/prisma/schema.prisma:138`). Only admins add or delete (`Domains.ts:42-44`, `:141-143`); any member can check verification (`Domains.ts:102-122`). Deleting is refused while templates, workflows, or active campaigns use the domain (`plunk/apps/api/src/services/DomainService.ts:243-299`); afterwards the SES identity is removed unless another project still uses the name (`DomainService.ts:303-323`). A background job re-checks **every** domain every five minutes (`plunk/apps/api/src/app.ts:484-493`, `plunk/apps/api/src/jobs/domain-verification.ts:23-110`).
- **Resend** allows a domain on one team at a time; the real owner can claim it back by adding a DNS record ([Resend: domain already registered](https://resend.com/docs/knowledge-base/domain-already-registered)).
- **Roles:** Postmark lets every role add and verify domains ([Postmark roles](https://postmarkapp.com/support/article/roles-permissions-in-postmark)); SendGrid makes create, view, update, and delete separate permissions ([SendGrid teammate permissions](https://www.twilio.com/docs/sendgrid/ui/account-and-settings/teammate-permissions)).

ADR-0016 said M1 checks a domain's state only when the customer presses "verify". SES itself keeps checking a new domain's records for about 72 hours (a rule of thumb from the SES docs; AWS's pages do not state an exact window), but Lakio only learns the result when it asks.

## Decision

1. **One workspace per exact name (`DM-2`).** A domain name, stored lowercase without a trailing dot, can be `PENDING`, `VERIFIED`, or `DEGRADED` in only one workspace at a time. Subdomains are separate names, so `mail.addispay.et` and `test.addispay.et` may live in different workspaces. Adding a name another workspace holds returns `409 DOMAIN_UNAVAILABLE` and never says which workspace holds it.
2. **Squatting is limited.** A `FAILED` domain no longer holds its name: when another workspace adds it, the old `FAILED` row is removed (with an audit event in the old workspace) and SES issues new records. Platform staff can release any domain in Django Admin. A self-service "claim it back with a DNS record" flow is left to M5.
3. **Roles (`DM-5`).** `DEVELOPER`, `ADMIN`, and `OWNER` may add and verify domains. Only `ADMIN` and `OWNER` may delete one, because deleting stops a workspace's mail at once. `VIEWER` and `ACCOUNTANT` can only see domains. Add, verify-state change, and delete are audit events.
4. **Deleting (`DM-6`).** Delete works at once and removes the domain row. Messages keep their own `from` address, so sent history is untouched. Messages still `queued` fail with `DOMAIN_NOT_VERIFIED` when the worker re-checks the domain ([ADR-0016](0016-sending-domain-states.md)). After the commit, a background job deletes the SES identity, but only if no workspace holds that name again by then.
5. **Pending check (`DM-7`).** Besides the "verify" button (rate-limited per domain), a background check on the `maintenance` queue asks SES about **`PENDING` domains only**, about every 10 minutes, until they become `VERIFIED` or `FAILED`. Watching `VERIFIED` domains for DNS drift remains M5, as ADR-0016 says.

## Consequences

- **Positive:** one proof can never unlock sending for two customers; a mistyped or squatted name frees itself; teams can set domains up without an admin, but cannot delete the company's mail by accident; customers who forget to press "verify" still go live.
- **Negative:** a squatter can hold a name for up to about 72 hours until the claim fails, and the real owner must ask staff before M5. Queued emails fail instead of finishing when a domain is deleted. The pending check adds a scheduled job and SES calls.
- **Security:** the `409` reveals only that the name is taken somewhere, which cannot be hidden if a name is given out once; it never names the other workspace.

## Alternatives Considered

- **Same name in several workspaces:** rejected; SES has one identity per name, so one proof would unlock all of them.
- **Claim-back flow in M1:** deferred to M5; more work than M1 needs while staff can release names by hand.
- **Plunk's admin-only add:** rejected; slows team setup for no safety gain. **Current role table (developers delete):** rejected; deleting stops all mail from the domain.
- **Block delete while mail is queued:** rejected; a stuck message could block the delete forever. **Soft delete:** rejected; extra states, and messages already keep their own `from`.
- **Button only:** rejected; customers who forget the button stay pending. **Plunk's check of every domain every five minutes:** rejected for M1; drift watching is M5's job.

## Links to Affected Docs

- [`../../features/mail/domains.md`](../../features/mail/domains.md)
- [`../tenancy.md`](../tenancy.md#who-may-do-what)
- [`../../product/open-questions-and-risks.md`](../../product/open-questions-and-risks.md) (`DM-2` to `DM-7`)
