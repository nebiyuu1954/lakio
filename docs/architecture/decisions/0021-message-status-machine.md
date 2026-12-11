- **Status:** accepted
- **Last reviewed:** 2026-12-11
- **Owner:** Nebiyu

# ADR-0021: Message Status Machine

- **Status:** Accepted (owner, 2026-12-11; architecture rule 4)
- **Date:** 2026-12-11

## Context

Architecture rule 4 says a message's status only moves forward, and stale or out-of-order updates are rejected. M1 had four statuses (`queued`, `sending`, `sent`, `failed`) and each change was written in the worker. M2 adds Amazon's reports (delivered, bounced, complained). Amazon sends them through SNS, which does not promise order or single delivery, so a late "delivered" can arrive after "complained", and the same report can arrive twice. Lakio emails also go to up to 50 addresses, each with its own outcome.

How others handle it:

- **Plunk** ranks outcomes (sent 1, delivered 2, opened 3, clicked 4, bounced 5, complained 6) and drops a status change that would move to a lower rank (`plunk/apps/api/src/controllers/Webhooks.ts:31-74`). Its comment records that without this, one complaint in five was lost on real data. Statuses with no rank (pending, sending, failed) are always replaced by an Amazon outcome. It reads the row and then writes it (`Webhooks.ts:713-726`), so two reports at the same moment can still race. Each Plunk email has one recipient.
- **The industry standard** is a finite state machine: a fixed table of allowed moves, enforced where the row is written, with a conditional update ("change it only if it is still X") so concurrent writers cannot both win.

## Decision

1. **Statuses:** `queued`, `sending`, `sent`, `delivered`, `bounced`, `complained`, `failed`.
2. **One table of allowed moves**, and one function that every status change goes through. Anything not in the table is refused:

   | To | Allowed from |
   | :--- | :--- |
   | `sending` | `queued` |
   | `sent` | `sending` |
   | `failed` | `queued`, `sending` |
   | `delivered` | `sending`, `sent`, `failed` |
   | `bounced` | `sending`, `sent`, `failed`, `delivered` |
   | `complained` | `sending`, `sent`, `failed`, `delivered`, `bounced` |

3. **Stronger outcome wins.** Amazon's outcomes are ranked delivered < bounced < complained. A stronger one replaces a weaker one (a spam complaint after delivery is normal); a weaker or repeated one is ignored.
4. **Several addresses: the most serious outcome.** The message shows the most serious outcome among its recipients. This follows from rule 3 when each address's report is applied in turn. Each address's own result is kept in the message's event timeline, built with SES feedback.
5. **Amazon's report overrides `failed`.** `failed` means Lakio gave up, but after a timeout Amazon may have taken the email after all (`EM-7`); its report is the truth.
6. **Enforced in one database step.** The move updates the row only if its current status is allowed, in a single conditional update. Two changes at the same moment cannot both win, and nothing is read first.
7. **A refused move is ignored and logged, not an error.** Late and repeated reports are normal, and the sender (Amazon or a retried job) cannot act on an error.

## Consequences

- **Positive:** a late report can never hide a bounce or complaint, so the suppression list (M2) and bounce rates (M5) can trust the status. One place holds all the rules.
- **Negative:** the message does not show per-address results until the event timeline exists. An email marked `failed` whose quota was given back can later prove delivered; quota for that case is settled with `EM-7` and M4.
- **Security:** a forged or replayed report still cannot move a message backwards; the signature checks for reports come with SES feedback.

## Alternatives Considered

- **First outcome is final:** rejected; a complaint after delivery would never show, and complainers must be blocked.
- **Last report wins:** rejected; Plunk measured one complaint in five lost this way.
- **Per-address status table now:** deferred to the event timeline with SES feedback.
- **One message per address (Plunk's model):** rejected; it changes the send API's answer.
- **`failed` is final:** rejected; the dashboard could show `failed` for an email that arrived, and a bounce would be lost.
- **Read, check, then write (Plunk):** rejected; two reports at once can race.
- **A database trigger as a second guard:** not now; every write already goes through one function, and the admin cannot edit messages.

## Links to Affected Docs

- [`../../features/mail/send-email.md`](../../features/mail/send-email.md#state-changes)
- [`../../features/mail/delivery-worker.md`](../../features/mail/delivery-worker.md)
- [`../../product/open-questions-and-risks.md`](../../product/open-questions-and-risks.md) (`EM-11`)
