- **Status:** accepted
- **Last reviewed:** 2026-12-14
- **Owner:** Nebiyu
- **Implementation:** implemented
- **Milestone:** M2

# Feature: Logs (`mail`)

## What it does

The dashboard's Logs page lists every email a workspace sent, newest first, with its status. Members filter by status, search by recipient or subject, and open one email to see its timeline: queued, sent to Amazon, then Amazon's report for each address (delivered, bounced, soft bounce, marked as spam). Developers and admins can also read the email itself. The page only reads; it never changes an email.

## Who can use it

| Caller | How they authenticate | Allowed |
| :--- | :--- | :--- |
| Dashboard user | Session cookie | `OWNER`, `ADMIN`, `DEVELOPER`: list, timeline, and body |
| Dashboard user | Session cookie | `VIEWER`: list and timeline, never the body ([ADR-0024](../../architecture/decisions/0024-email-bodies-hidden-from-viewers.md)) |
| Dashboard user | Session cookie | `ACCOUNTANT`: refused (`403`) ([role table](../../architecture/tenancy.md#who-may-do-what)) |
| API client | API key | Not available in v1 |

## Needs (dependencies)

| From | What it needs | Why |
| :--- | :--- | :--- |
| `mail` | Emails from [send email](send-email.md); timeline rows from [SES feedback](ses-feedback.md) | What the page shows |
| `accounts` | Membership and role | Who may see logs and bodies |

## Inputs

| Kind | Name | Example |
| :--- | :--- | :--- |
| HTTP request | `GET /api/workspaces/{id}/messages` | `?status=bounced&search=hana&page=1&page_size=25` |
| HTTP request | `GET /api/workspaces/{id}/messages/{message_id}` | — |

`search` matches part of any recipient address or the subject, ignoring case. `status` is one of the [status machine's](send-email.md#state-changes) statuses; anything else is `400`.

## Outputs

| Kind | What | Example |
| :--- | :--- | :--- |
| HTTP response | A page of emails (25 by default, 100 at most), without bodies | See below |
| HTTP response | One email with its timeline and its [attachments](attachments.md) (name, type, size); `html`, `text` and `attachments` are `null` for `VIEWER` | See below |

Example list item:

    { "id": "1f0c…", "from_email": "otp@addispay.et", "to": ["hana@example.com"],
      "subject": "Your login code", "status": "bounced", "error_code": "",
      "created_at": "2026-12-10T09:00:00Z", "sent_at": "2026-12-10T09:00:02Z" }

Example detail (for a `VIEWER`):

    { "id": "1f0c…", "stream": "transactional", "from_name": "AddisPay", "reply_to": "",
      "status": "bounced", "error_message": "", "updated_at": "…",
      "content_visible": false, "html": null, "text": null, "attachments": null,
      "events": [ { "kind": "bounced", "recipient": "hana@example.com",
                    "detail": { "bounce_type": "Permanent", "diagnostic_code": "550 5.1.1" },
                    "simulated": false, "occurred_at": "2026-12-10T09:00:04Z" } ] }

## Data it owns

None. It reads `Message` ([send email](send-email.md)), `MessageEvent` ([SES feedback](ses-feedback.md)) and `Attachment` ([attachments](attachments.md)); never the files themselves.

## Failure cases

| What goes wrong | What the caller sees | What the system does |
| :--- | :--- | :--- |
| Not signed in | `403` | Nothing |
| `ACCOUNTANT` | `403` | Nothing |
| Another workspace's email, or a workspace you are not in | `404` | Nothing; never `403`, so ids do not leak |
| Unknown `status` filter | `400` | Nothing |

## Security and tenancy

- Every query is scoped to the workspace in the URL, including the timeline rows; a timeline row from another workspace never shows even if it points at this email.
- Bodies hold login codes and reset links, so the server leaves them out for `VIEWER` ([ADR-0024](../../architecture/decisions/0024-email-bodies-hidden-from-viewers.md)). The list never includes bodies.
- Customer HTML is shown only in a locked frame with an empty `sandbox` and a strict content security policy ([security guidelines](../../development/security-guidelines.md), "No unsafe HTML"). It is never placed in the dashboard page itself.
- A suspended or archived workspace can still read its logs.

## How it works (concepts)

The status badge is the email's overall result (the most serious one across its addresses, see [status machine](../../development/concepts.md)); the timeline shows each address's own result. "Queued" and "Sent to Amazon" come from the email's own times; the rest come from Amazon's reports. Emails to Amazon's test addresses are marked "Test address". Content older than 90 days has been erased by the [retention sweep](sweeps.md); the page says so and shows when (`body_erased_at`). The open email is kept in the page address (`?email=<id>`), so a link opens it directly; the Suppressions page uses this for "View email".

## Decisions and rejected alternatives

| Decision | Why | Rejected alternatives | Record |
| :--- | :--- | :--- | :--- |
| `VIEWER` sees the timeline but not the body | Read-only members should not read login codes | Everyone who sees logs reads bodies (Plunk, Resend) | [ADR-0024](../../architecture/decisions/0024-email-bodies-hidden-from-viewers.md), `EM-14` |
| Body in a fully locked frame | Customer HTML can never run code in the dashboard | Plunk's frame with same-origin access | ADR-0024 |
| Status filter and recipient/subject search | What members look for first | Filters by key and domain (M3) | `EM-14` |

## Tests that prove it

- [x] `OWNER`, `ADMIN`, `DEVELOPER`, `VIEWER` get the list, newest first, without bodies; `ACCOUNTANT` gets `403` on list and detail
- [x] Another workspace's emails never appear and its email ids are `404`; signed-out visitors are refused
- [x] Status filter, search by part of an address (any case) or subject, and both together; an unknown status is `400`; the list is paged
- [x] Builders see the body and the timeline oldest first; `VIEWER` gets `null` bodies and the login code never appears in the response
- [x] Another workspace's timeline rows never show
- [x] A suspended workspace can still read its logs
- [x] Dashboard: list, filters return to page 1, opening a row, empty state, per-address timeline with Amazon's reasons and test-address mark, locked frame, hidden content for `VIEWER`, failed-email reason

## Where the code is

- Endpoints and queries: [`backend/apps/mail/features/logs/`](../../../backend/apps/mail/features/logs/) (`selectors.py`, `serializers.py`, `views.py`, `urls.py`)
- Backend tests: [`backend/apps/mail/tests/test_logs_api.py`](../../../backend/apps/mail/tests/test_logs_api.py)
- Dashboard page: [`frontend/src/modules/mail/features/logs/`](../../../frontend/src/modules/mail/features/logs/) (`pages/LogsPage.tsx`, `components/`, `preview.ts`)
- Dashboard tests: [`frontend/src/modules/mail/features/logs/__tests__/logsPanel.test.tsx`](../../../frontend/src/modules/mail/features/logs/__tests__/logsPanel.test.tsx)

## Related

- [Send email](send-email.md), [SES feedback](ses-feedback.md), [suppressions](suppressions.md)
- [ADR-0024](../../architecture/decisions/0024-email-bodies-hidden-from-viewers.md)
- [M2 milestone](../../roadmap/m2-reliable-delivery.md)
