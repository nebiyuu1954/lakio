- **Status:** accepted
- **Last reviewed:** 2026-12-11
- **Owner:** Nebiyu
- **Implementation:** implemented
- **Milestone:** M0

# Feature: Audit Log (`accounts`)

## What it does

Keeps a permanent, per-workspace record of who changed what and when: workspace changes, member changes, invitations, and API key actions, including refused attempts on keys. Workspace `OWNER`s and `ADMIN`s can read it page by page in the dashboard.

## Who can use it

| Caller | How | Allowed |
| :--- | :--- | :--- |
| Other features' services | Call the recording helper inside their own transaction | Write events |
| Dashboard user | Session cookie | `OWNER`, `ADMIN` read ([role table](../../architecture/tenancy.md#who-may-do-what)) |

## Needs (dependencies)

| From | What it needs | Why |
| :--- | :--- | :--- |
| `workspaces` | Membership and role check | Only owners and admins may read |
| `core` | Pagination | Long lists come in pages |

## Inputs

| Kind | Name | Notes |
| :--- | :--- | :--- |
| Function call | Record an event: workspace, actor, action, target type, target id, metadata | Called by `workspaces`, `invitations`, `api_keys`; later by `mail` and `billing` |
| HTTP request | `GET /api/workspaces/{id}/audit-events` | Optional `?category=` (`team`, `api_keys`, `invitations`, `domains`, `suppressions`, `workspace`), `?action=`, `?target_type=`, `?page=`, `?page_size=`; an unknown category is `400 VALIDATION_ERROR` |

## Outputs

| Kind | What |
| :--- | :--- |
| Data written | One `AuditEvent` row per recorded action |
| HTTP response | Newest first, 25 per page by default (100 at most), with total `count` and `next` / `previous` links |

Example response (`GET …/audit-events?action=workspace.archived`):

    { "count": 1, "next": null, "previous": null,
      "results": [ { "actor_email": "abebe.k@fintech.et", "action": "workspace.archived",
                     "target_type": "Workspace", "target_id": "b4c1…",
                     "metadata": { "previous_status": "ACTIVE", "revoked_api_keys_count": 2 },
                     "created_at": "2026-12-02T13:50:00Z" } ] }

### Actions recorded today

Each event saves the names it needs **at the moment it happens** (emails, key names, roles), so the history stays readable after people leave or keys are renamed.

| Filter group (`category`) | Action | Readable names saved in `metadata` |
| :--- | :--- | :--- |
| `workspace` | `workspace.created` | `name`, `status` |
| `workspace` | `workspace.updated` | `changed_fields`, the new `name`, and `changes` with each field's `from` and `to` |
| `workspace` | `workspace.review_submitted` | `from_status`, `to_status` |
| `workspace` | `workspace.review_approved`, `workspace.review_rejected` | `from_status`, `to_status`, and `by: "lakio_team"` (done by Lakio staff) |
| `workspace` | `workspace.archived` | `previous_status`, how many keys and invitations were revoked |
| `team` | `workspace.ownership_transferred` | `from_email`, `to_email`; the old owner's drop to Admin is logged as its own `member.role_updated` just before it, with `reason: "ownership_transferred"` |
| `team` | `member.role_updated` | `email`, `old_role`, `new_role` |
| `team` | `member.removed` | `email`, revoked key ids |
| `invitations` | `invitation.created`, `invitation.revoked`, `invitation.accepted` | `email`, `role` |
| `api_keys` | `api_key.created` | `name`, `prefix`, `environment`, `scopes`, expiry |
| `api_keys` | `api_key.revoked` | `name`, `prefix` |
| `api_keys` | `api_key.create_denied`, `api_key.revoke_denied` | `reason`, what was asked for |
| `domains` | `domain.added`, `domain.status_changed`, `domain.deleted`, `domain.released` | `name`; `from_status`, `to_status`; `status`; `reason` (`claimed` or `staff`) ([domains](../mail/domains.md)) |

New features add their actions to this table, with the names their Details need.

**In the dashboard.** The Audit Trail tab never shows codes or model names. Its columns are **Timestamp** ("3 hours ago" within the last 24 hours, the full date and time after that; hovering shows the full time), **Who** (the actor's email, kept even after their account is deleted; "Lakio team" for go-live decisions by Lakio staff; "Lakio (automatic)" for domain changes found by Lakio's own checks), **What happened** (only the action, such as "Changed role", "Transferred ownership", or "Created an API key"; hovering shows its code for developers), and **Details** (who or what it was about and the values, such as "abel@addispay.et · Developer → Admin", "New owner: abebe@fintech.et", "AddisPay OTP → AddisPay", or "\"Production\" · Live key · Full access"; a "Denied" badge with the reason for refused attempts; never a key prefix). Details never repeats the person in Who: an ownership transfer names only the new owner, and a join names only the role. A transfer stays two rows but reads as one entry: "Transferred ownership" (New owner: …), then an indented "Changed role" in the same text style as every row, with the usual row line between them only under What happened and Details, for the old owner (Owner → Admin) that leaves Timestamp and Who blank. Transfers made before this change have only the first row. Filter buttons pick a group: All, Team, API keys, Invitations, Workspace, Domains. Events saved before names were kept were filled in once from people and keys that still exist (migration `0002`); the rest show what they can (an old rename cannot show the previous name). The Overview "Recent activity" card shows the action, with the actor and details underneath.

## Data it owns

**`AuditEvent`**

| Field | Meaning |
| :--- | :--- |
| `workspace` | Whose history; **a workspace with history cannot be deleted** |
| `actor` | Who did it; emptied (not deleted) if that user is deleted |
| `actor_email` | The actor's email, saved when the event happens so it outlives the account |
| `action` | What happened, such as `member.removed` |
| `target_type`, `target_id` | What it happened to |
| `metadata` | Extra facts, including the readable names above, with secrets removed |
| `created_at` | When |

Events are never edited or deleted through the app. Removing old history is a staff-only retention job (not built yet).

## State changes

None: events are only ever added.

## Failure cases

| What goes wrong | What the caller sees | What the system does |
| :--- | :--- | :--- |
| Reader is `DEVELOPER`, `ACCOUNTANT`, or `VIEWER` | `403 PERMISSION_DENIED` | Nothing |
| Not a member of the workspace | `404 NOT_FOUND` | Reveals nothing |
| The change being recorded is rolled back | Nothing extra | The event is rolled back with it |
| Metadata contains a secret field (`password`, `token`, `secret`, `raw_token`, `raw_key`, `token_hash`, `key_hash`) | Not stored | The field is dropped before saving |

## Security and tenancy

- Every read is scoped to the workspace in the URL ([`tenancy.md`](../../architecture/tenancy.md)).
- Secrets can never land in the log, even if a feature passes them by mistake.
- Saved emails are personal data kept after a person leaves. When account erasure is built, it replaces them with "Deleted user" in the history ([R5](../../product/open-questions-and-risks.md#risks)).
- Failed API-key logins on `/v1` are **not** audit events; ADR-0013 plans structured server logs for them, not built yet ([ADR-0013](../../architecture/decisions/0013-api-key-lifecycle-scope-and-expiry.md)).

## How it works (concepts)

- **Audit log** and **database transaction:** [concepts](../../development/concepts.md#foundations-m0). The event is written in the same transaction as the change, so a saved change always has its event and a cancelled change never leaves one ([`conventions.md`](../../architecture/backend/conventions.md#transactions-and-side-effects)).

## Decisions and rejected alternatives

| Decision | Why | Rejected alternatives | Record |
| :--- | :--- | :--- | :--- |
| Lakio staff show as "Lakio team" | Customers see the company, not a staff member's personal email (as Stripe and GitHub do); the API returns no actor for these events, while the staff account stays in `actor` for Django Admin only | Showing the staff member's email | Owner decision, 2026-12-08 |
| Write in the same transaction | Change and history always agree | Logging later in the background (events lost if a worker dies) | — |
| History blocks workspace deletion | Compliance history cannot vanish by accident | Deleting history with the workspace | [ADR-0011](../../architecture/decisions/0011-suspended-workspace-recovery-and-archiving.md) |
| Page numbers with totals | Dashboard can show counts and jump to a page | One unbounded list | — |
| Dashboard table hides raw `metadata` | Raw extra facts were unreadable and pushed the table into sideways scrolling | A raw metadata column | — |
| Save readable names with each event; the dashboard writes the wording | History stays clear after people leave; the wording stays in one place in the dashboard, ready for Amharic later. This is how audit logs normally work (a snapshot of what was true then) | Showing codes and model names; sentences without saved names (role and removal rows could only say "a member"); the server writing finished sentences | Owner decision, 2026-12-07 |

## Tests that prove it

- [x] Pagination, `action` and `target_type` filters, secret removal, and role rules
- [x] History blocks workspace deletion and survives the actor's deletion
- [x] Events keep emails, key names, roles, and the actor's email after the person is deleted
- [x] Workspace changes save the value before and after
- [x] Approving or rejecting a review in Django Admin is logged as "Lakio team" and never reveals the staff account; other admin edits are not logged as decisions
- [x] An ownership transfer also logs the old owner's change to Admin, listed under the transfer and shown as one entry with it
- [x] The one-time fill adds emails and key names to older events
- [x] `category` filter returns the right groups and rejects unknown values
- [x] Dashboard tab shows the action and its details, no codes or model names, marks denied attempts, and applies the group filter and pagination
- [x] Every action has its wording, the subject sits in details without repeating Who, older events show what they can, unknown codes become readable words
- [x] Times read as "hours ago" for the last 24 hours and as a full timestamp after that

## Where the code is

- Backend endpoints and the event writer: [`backend/apps/accounts/features/audit/`](../../../backend/apps/accounts/features/audit/)
- Backend model: [`backend/apps/accounts/models/audit.py`](../../../backend/apps/accounts/models/audit.py)
- One-time fill of older events: [`backend/apps/accounts/migrations/0002_audit_actor_email.py`](../../../backend/apps/accounts/migrations/0002_audit_actor_email.py)
- Backend tests: [`backend/apps/accounts/tests/test_audit.py`](../../../backend/apps/accounts/tests/test_audit.py)
- Dashboard Audit tab: [`frontend/src/modules/accounts/features/audit/`](../../../frontend/src/modules/accounts/features/audit/)
- Overview "Recent activity" card: [`frontend/src/modules/accounts/features/workspaces/pages/OverviewPage.tsx`](../../../frontend/src/modules/accounts/features/workspaces/pages/OverviewPage.tsx)
- Dashboard wording for each action: [`frontend/src/modules/accounts/features/audit/describe.ts`](../../../frontend/src/modules/accounts/features/audit/describe.ts)
- Dashboard tests: [`frontend/src/modules/accounts/features/audit/__tests__/`](../../../frontend/src/modules/accounts/features/audit/__tests__/)

## Related

- Who writes events: [`workspaces.md`](workspaces.md), [`invitations.md`](invitations.md), [`api-keys.md`](api-keys.md)
