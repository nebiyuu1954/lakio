- **Status:** accepted
- **Last reviewed:** 2026-12-11
- **Owner:** Nebiyu
- **Implementation:** implemented
- **Milestone:** M2

# Feature: Suppression List (`mail`)

## What it does

Each workspace has a "do not send" list. An address goes on it when Amazon reports a hard bounce (the address does not exist) or a spam complaint, or when a member adds it by hand. Lakio then refuses to email that address from that workspace. Members can see why each address is blocked and remove an accidental bounce, but never a complaint. This protects the sending reputation every Lakio customer shares.

## Who can use it

| Caller | How they authenticate | Allowed |
| :--- | :--- | :--- |
| Dashboard user | Session cookie | `OWNER`, `ADMIN`, `DEVELOPER`: see, add, clear ([role table](../../architecture/tenancy.md#who-may-do-what)) |
| Dashboard user, other roles | Session cookie | Refused (`403`) |
| API client | API key | Not this feature directly; a send to a blocked address is refused ([send email](send-email.md)) |
| Amazon's reports | SNS signature | Add bounces and complaints automatically ([SES feedback](ses-feedback.md)) |

## Needs (dependencies)

| From | What it needs | Why |
| :--- | :--- | :--- |
| `mail` | [SES feedback](ses-feedback.md) | Hard bounces and complaints add addresses |
| `accounts` | Membership, role, and workspace state; the audit log | Who may change the list; a disabled workspace may only read; adds and clears are recorded |

## Inputs

| Kind | Name | Example |
| :--- | :--- | :--- |
| HTTP request | `GET /api/workspaces/{id}/suppressions` | `?search=abebe&reason=bounce&page=1` |
| HTTP request | `POST /api/workspaces/{id}/suppressions` | `{ "email": "abebe@example.com", "note": "Asked us to stop" }` |
| HTTP request | `DELETE /api/workspaces/{id}/suppressions/{suppression_id}` | — |
| Internal | A hard bounce or complaint applied by SES feedback | — |
| Internal | The send check (`POST /v1/emails`) and the worker's re-check | — |

## Outputs

| Kind | What | Example |
| :--- | :--- | :--- |
| HTTP response, list | `200`, 25 per page, newest first | Below |
| HTTP response, add | `201` with the new row | — |
| HTTP response, clear | `204` | — |
| HTTP response, send to a blocked address | `422 RECIPIENT_SUPPRESSED` | Below |
| Audit events | `suppression.added`, `suppression.cleared` (category `suppressions`) | `{ "email": "abebe@example.com", "reason": "manual" }` |

Example list row:

    {
      "id": "3f2a…",
      "email": "abebe@example.com",
      "reason": "bounce",
      "detail": { "bounce_type": "Permanent", "bounce_sub_type": "General", "diagnostic_code": "smtp; 550 5.1.1 user unknown" },
      "note": "",
      "message": "8c0b6f2e-…",
      "created_at": "2026-12-11T09:00:05Z",
      "can_clear": true
    }

Example refused send (`422`):

    {
      "code": "RECIPIENT_SUPPRESSED",
      "message": "One or more recipients are on this workspace's suppression list. Remove them and send again.",
      "details": { "suppressed": [ { "email": "abebe@example.com", "reason": "complaint" } ] },
      "request_id": "…"
    }

## Data it owns

| Table | Important fields | Notes |
| :--- | :--- | :--- |
| `Suppression` | workspace, address (lower-case), reason (`manual`, `bounce`, `complaint`), the message that caused it, Amazon's details, note, who added it, times | One row per workspace and address; workspace-scoped |

## State changes

| From | To | Triggered by |
| :--- | :--- | :--- |
| Not listed | `manual` | A member adds the address |
| Not listed | `bounce` / `complaint` | Amazon's hard bounce / complaint |
| `manual` | `bounce` or `complaint` | A stronger report arrives |
| `bounce` | `complaint` | A complaint arrives |
| `manual` or `bounce` | Not listed | A member clears it |
| `complaint` | — | Never changes or clears |

## Failure cases

| What goes wrong | What the caller sees | What the system does |
| :--- | :--- | :--- |
| Send to a blocked address | `422 RECIPIENT_SUPPRESSED` naming each one | Nothing saved, sent, or charged; the `Idempotency-Key` stays unused |
| Address blocked after the send was accepted | Message status `failed`, code `RECIPIENT_SUPPRESSED` | Nothing sent; quota given back |
| Add an address already listed | `409 ALREADY_SUPPRESSED` | Nothing changes |
| Add an invalid address | `400 VALIDATION_ERROR` | Nothing written |
| Clear a complaint | `409 COMPLAINT_CANNOT_BE_CLEARED` | Nothing changes |
| Unknown `reason` filter | `400 VALIDATION_ERROR` | — |
| Role not allowed | `403` | Nothing changes |
| Workspace suspended or archived | Reads work; adds and clears are `403 WORKSPACE_DISABLED` | — |
| Another workspace's suppression id or workspace | `404 NOT_FOUND` | Reveals nothing |

## Security and tenancy

- Every read and write goes through `for_workspace()`; the send check looks only at the sender's own workspace. A bounce in one workspace never blocks the address elsewhere, and nothing reveals another workspace's list (tests).
- Roles follow the [role table](../../architecture/tenancy.md#who-may-do-what); a disabled workspace can only read.
- The refusal names only the developer's own addresses. Amazon's details never include the email body.
- Adds and clears are audited with the address and reason; automatic additions are recorded as timeline events on the message ([SES feedback](ses-feedback.md)).
- **Security review, 2026-12-11** (checklist B, tenancy and roles; checklist C, "suppression is per workspace"): no problems found.

## How it works (concepts)

- **[Bounces, complaints, suppression](../../development/concepts.md#reliable-delivery-m2):** a hard bounce means the address does not exist; a complaint means the person said no. Mailing either again harms the shared sending reputation.
- **Checked twice:** once when the request arrives (a quick, clear refusal) and again just before sending, for an address blocked in between.
- **Stronger reason wins:** a complaint replaces a bounce, which replaces a manual block, so the most important reason is shown and a complaint can never be cleared by accident.

## Decisions and rejected alternatives

| Decision | Why | Rejected alternatives | Record |
| :--- | :--- | :--- | :--- |
| Bounce, complaint, or by hand; newsletter unsubscribes never block login codes | Customers can honour "never email me"; transactional mail keeps flowing | Automatic only | [ADR-0023](../../architecture/decisions/0023-per-workspace-suppression-list.md), `EM-5` |
| Refuse the whole send and name the blocked addresses | The developer knows at once; nothing half-sent | Send to the rest; accept and fail later | ADR-0023, `EM-13` |
| Blocks last until a member clears them; complaints never | Protects the shared reputation | Bounces expire after 90 days | ADR-0023, `EM-13` |
| Per workspace, not Amazon's account-wide list | Rule 5; one customer's bounce must not block others | Amazon's list (Plunk, transactional) | ADR-0023 |

## Tests that prove it

- [x] Hard and unclear bounces and complaints block the address with Amazon's reason; soft bounces do not; only the bounced address is blocked
- [x] A stronger reason replaces a weaker one, never the reverse; addresses are stored lower-case
- [x] Simulator bounces block like real ones
- [x] A bounce never blocks another workspace, and another workspace's block never stops a send
- [x] A send to a blocked address (any case) is refused, names it, saves nothing, and leaves the `Idempotency-Key` unused
- [x] The worker fails a message whose address was blocked after it was accepted, without sending, and gives the quota back
- [x] Stand-in exit demo: a signed sample bounce report blocks the address, and the next send to it is refused
- [x] `OWNER`, `ADMIN`, `DEVELOPER` see the list with reasons; `VIEWER` and `ACCOUNTANT` cannot see or change it
- [x] Search and reason filter work; an unknown reason is `400`
- [x] Adding by hand works and is audited; adding twice or an invalid address is refused
- [x] Clearing a bounce or manual block works, is audited, and lets the address be emailed again; a complaint can never be cleared
- [x] Another workspace's suppression is `404`; a disabled workspace can read but not change the list
- [x] Dashboard: reasons and Amazon details shown, a complaint never offers Clear, clearing asks first, adding by hand trims the address, an already-blocked address shows the server message, a disabled workspace is read-only, "View email" opens the email in Logs

## Where the code is

- Model: [`backend/apps/mail/models/suppression.py`](../../../backend/apps/mail/models/suppression.py)
- Rules, endpoints, and routes: [`backend/apps/mail/features/suppressions/`](../../../backend/apps/mail/features/suppressions/) (`services.py`, `serializers.py`, `views.py`, `urls.py`)
- Used by: the send rules ([`sending/services.py`](../../../backend/apps/mail/features/sending/services.py)), the worker ([`sending/tasks.py`](../../../backend/apps/mail/features/sending/tasks.py)), and SES feedback ([`sns_feedback/services.py`](../../../backend/apps/mail/features/sns_feedback/services.py))
- Tests: [`backend/apps/mail/tests/test_suppressions.py`](../../../backend/apps/mail/tests/test_suppressions.py)
- Dashboard page: [`frontend/src/modules/mail/features/suppressions/`](../../../frontend/src/modules/mail/features/suppressions/) (`pages/SuppressionsPage.tsx`, `components/`)
- Dashboard tests: [`frontend/src/modules/mail/features/suppressions/__tests__/suppressionsPanel.test.tsx`](../../../frontend/src/modules/mail/features/suppressions/__tests__/suppressionsPanel.test.tsx)

## Related

- [SES feedback](ses-feedback.md), [send email](send-email.md), [delivery worker](delivery-worker.md)
- [ADR-0023](../../architecture/decisions/0023-per-workspace-suppression-list.md), [ADR-0022](../../architecture/decisions/0022-ses-feedback-through-signed-sns.md)
- [M2 milestone](../../roadmap/m2-reliable-delivery.md)
