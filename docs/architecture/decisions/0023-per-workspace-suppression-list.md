- **Status:** accepted
- **Last reviewed:** 2026-12-11
- **Owner:** Nebiyu

# ADR-0023: Per-Workspace Suppression List

- **Status:** Accepted (decides `EM-5` and `EM-13`; owner, 2026-12-11; architecture rule 5)
- **Date:** 2026-12-11

## Context

Architecture rule 5 says bounces and complaints are kept per workspace and block future sends, never leaking across workspaces. Every Lakio customer shares one Amazon SES account, so emailing addresses that bounce or complain hurts everyone's delivery. [ADR-0022](0022-ses-feedback-through-signed-sns.md) now gives Lakio Amazon's reports. The questions were: what puts an address on the list, what a send to a blocked address does, and how long a block lasts.

How others handle it:

- **Plunk** marks the contact `subscribed: false` on a hard bounce or complaint (`plunk/apps/api/src/controllers/Webhooks.ts:617-623`). Only marketing sends check that flag (`plunk/apps/api/src/services/EmailService.ts:55-72`); transactional sends rely on Amazon's own account-wide list.
- **The industry standard** (Postmark, Resend, Amazon's account-level suppression list): hard bounces and complaints are blocked automatically, members can add addresses by hand, an accidental bounce can be removed, and blocks last until removed. Postmark refuses an API send to a blocked address with an error.

## Decision

1. **Three ways onto the list (`EM-5`):** a hard (or unclear) bounce, a spam complaint, or a member adding the address by hand. A soft bounce never blocks ([ADR-0022](0022-ses-feedback-through-signed-sns.md)). Marketing unsubscribes (v2) will never block transactional mail such as login codes.
2. **One row per workspace and address,** lower-case. A stronger reason replaces a weaker one: manual < bounce < complaint. Bounces from Amazon's mailbox simulator block like real ones, so the exit demo is real.
3. **A send to a blocked address is refused (`EM-13`):** `422 RECIPIENT_SUPPRESSED` naming each blocked address and why; nothing is saved, sent, or charged, and an `Idempotency-Key` stays unused. The delivery worker checks again just before sending; an address blocked in between fails the message with `RECIPIENT_SUPPRESSED`.
4. **Blocks last until a member clears them (`EM-13`).** `OWNER`, `ADMIN`, and `DEVELOPER` may see the list, add addresses, and clear a bounce or manual block ([role table](../tenancy.md#who-may-do-what)). **A complaint can never be cleared:** that person said no. Adding and clearing are written to the audit log.
5. **Never across workspaces:** every read and write is scoped to the workspace; the send check looks only at the sender's own workspace, and a bounce in one workspace never blocks the address elsewhere.

## Consequences

- **Positive:** repeated sends to dead or unwilling addresses stop at once, protecting the shared sending reputation; developers learn immediately why a send was refused.
- **Negative:** one blocked address refuses a whole request of up to 50 addresses; the developer must remove it. An address that comes back to life stays blocked until someone clears it.
- **Security:** the refusal names the developer's own addresses only. No count, error, or timing reveals another workspace's list.

## Alternatives Considered

- **Bounces and complaints only, no manual adding:** rejected; customers need to honour "never email me" requests from outside Lakio.
- **Send to the other addresses and drop the blocked ones:** rejected; a one-address login code would "succeed" without being sent.
- **Accept and fail later:** rejected; the developer only finds out by checking the status.
- **Bounces expire after 90 days:** rejected; it risks extra bounces on the shared reputation.
- **Rely on Amazon's account-wide list (Plunk, for transactional):** rejected; it is shared by every workspace, so one customer's bounce would block the address for all.

## Links to Affected Docs

- [`../../features/mail/suppressions.md`](../../features/mail/suppressions.md)
- [`../../features/mail/send-email.md`](../../features/mail/send-email.md)
- [`../../product/open-questions-and-risks.md`](../../product/open-questions-and-risks.md) (`EM-5`, `EM-13`)
