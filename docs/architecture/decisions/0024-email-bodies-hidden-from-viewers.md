- **Status:** accepted
- **Last reviewed:** 2026-12-11
- **Owner:** Nebiyu

# ADR-0024: Email Bodies Hidden from Viewers in the Dashboard Logs

- **Status:** Accepted (decides `EM-14`; owner, 2026-12-11)
- **Date:** 2026-12-11

## Context

M2 adds a Logs page where members open a sent email to see its timeline. Showing the email itself (HTML and plain text) helps developers debug. But Lakio's customers send login codes, password-reset links, and receipts. A read-only member reading a customer's login code is a security risk.

How others handle it:

- **Plunk** shows the preview to every project member (`plunk/apps/web/src/components/EmailPreviewModal.tsx`). Its preview frame allows same-origin access to measure height (`EmailPreviewModal.tsx:165`).
- **Resend and Postmark** show the body to every team member. Neither has a read-only role that hides it.
- **Lakio's role table** already lets `VIEWER` see delivery logs and keeps `ACCOUNTANT` away from recipients and content ([role table](../tenancy.md#who-may-do-what)).

## Decision

1. **`OWNER`, `ADMIN`, and `DEVELOPER` see email bodies;** `VIEWER` sees the list, recipients, subject, status, and timeline, but never the body. The server leaves the body out of the response for `VIEWER`; the dashboard does not just hide it. `ACCOUNTANT` sees no logs at all, as before.
2. **Bodies are shown only in a fully locked frame:** an empty `sandbox` (no scripts, forms, pop-ups, or same-origin access) and a content security policy that allows only images, inline styles, and fonts. This is stricter than Plunk's frame.

## Consequences

- **Positive:** a read-only member can watch delivery without being able to read login codes or reset links.
- **Negative:** subjects stay visible to `VIEWER`, so a customer who puts a code in the subject exposes it. The locked frame has a fixed height, because it cannot be measured from outside.
