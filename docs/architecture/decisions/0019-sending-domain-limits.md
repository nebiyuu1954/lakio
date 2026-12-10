- **Status:** accepted
- **Last reviewed:** 2026-12-09
- **Owner:** Nebiyu

# ADR-0019: Sending Domain Limits and Renewable Holds

- **Status:** Accepted (extends [ADR-0018](0018-sending-domain-ownership-and-removal.md); from the M1 security review)
- **Date:** 2026-12-09

## Context

The M1 security review ([security guidelines](../../development/security-guidelines.md), checklists B and D) found two gaps in the domain rules of [ADR-0018](0018-sending-domain-ownership-and-removal.md):

1. **No limit on domains.** Each domain is an identity in Lakio's one shared Amazon SES account, which allows about 10,000 identities per region, and the pending check asks SES about every `PENDING` domain every 10 minutes. One person could add thousands of names, across as many workspaces as they open, and use up that shared allowance or slow SES's answers for every customer. It would also let them hold many real companies' names at once.
2. **Holds can be renewed.** ADR-0018 says a squatter holds a name for at most about 72 hours. But pressing "verify" on a `FAILED` domain starts it again as `PENDING`, and so does deleting and re-adding it. So a squatter can keep renewing the hold; the name is free only between a failure and the next restart.

How others handle it:

- **Plunk** has no limit on domains per project; adding checks only that no other project holds the name (`plunk/apps/api/src/controllers/Domains.ts:55-90`).
- **Resend** limits domains by plan and lets the real owner take a name back by adding a DNS record ([Resend: domain already registered](https://resend.com/docs/knowledge-base/domain-already-registered)).

## Decision

1. **A workspace holds at most 10 domains,** in any state. Adding an eleventh is refused with `409 DOMAIN_LIMIT_REACHED`.
2. **One person has at most 10 domains waiting to verify (`PENDING`) at a time,** counted across every workspace, by who added them. Adding or restarting one more is refused with the same code. Opening more workspaces does not lift it.
3. **Renewable holds are accepted until the claim-back flow.** The "domain unavailable" error already tells the real owner to contact support, and staff can release any domain in Django Admin. The DNS-record claim-back flow (ADR-0018, M5) must ship before public launch.

## Consequences

- **Positive:** one person can no longer exhaust the shared SES identities or flood the pending check; bulk squatting is capped at 10 names per person at a time.
- **Negative:** an agency with more than 10 brands needs more workspaces; the limits are checked before saving, so two adds at the same instant can pass one over the limit (harmless at this size). A determined squatter can still hold one name by renewing it until support steps in.
- **Security:** limit errors name only the limit, never other workspaces.

## Alternatives Considered

- **No limit, like Plunk:** rejected; Plunk runs one sender per install, Lakio shares one SES account across all customers.
- **Per-workspace limit only:** rejected; one person can open many workspaces.
- **Bigger limits (50 per workspace, 25 pending):** rejected for now; raise them when real customers ask.
- **Claim-back flow now:** deferred; a bigger feature than M1 needs while staff can release names.
- **Only one restart per name:** rejected; it annoys slow genuine customers and delete-and-re-add gets around it.

## Links to Affected Docs

- [`../../features/mail/domains.md`](../../features/mail/domains.md)
- [`../../product/open-questions-and-risks.md`](../../product/open-questions-and-risks.md) (`SEC-1`)
