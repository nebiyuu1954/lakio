- **Status:** accepted
- **Last reviewed:** 2026-12-06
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
| HTTP request | `GET /api/workspaces/{id}/audit-events` | Optional `?action=`, `?target_type=`, `?page=`, `?page_size=` |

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

| Area | Actions |
| :--- | :--- |
| Workspace | `workspace.created`, `workspace.updated`, `workspace.review_submitted`, `workspace.ownership_transferred`, `workspace.archived` |
| Members | `member.role_updated`, `member.removed` |
| Invitations | `invitation.created`, `invitation.revoked`, `invitation.accepted` |
| API keys | `api_key.created`, `api_key.revoked`, `api_key.create_denied`, `api_key.revoke_denied` |

New features add their actions to this table.

## Data it owns

**`AuditEvent`**

| Field | Meaning |
| :--- | :--- |
| `workspace` | Whose history; **a workspace with history cannot be deleted** |
| `actor` | Who did it; emptied (not deleted) if that user is deleted |
| `action` | What happened, such as `member.removed` |
| `target_type`, `target_id` | What it happened to |
| `metadata` | Extra facts, with secrets removed |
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
- Failed API-key logins on `/v1` are **not** audit events; ADR-0013 plans structured server logs for them, not built yet ([ADR-0013](../../architecture/decisions/0013-api-key-lifecycle-scope-and-expiry.md)).

## How it works (concepts)

- **Audit log** and **database transaction:** [concepts](../../development/concepts.md#foundations-m0). The event is written in the same transaction as the change, so a saved change always has its event and a cancelled change never leaves one ([`conventions.md`](../../architecture/backend/conventions.md#transactions-and-side-effects)).

## Decisions and rejected alternatives

| Decision | Why | Rejected alternatives | Record |
| :--- | :--- | :--- | :--- |
| Write in the same transaction | Change and history always agree | Logging later in the background (events lost if a worker dies) | — |
| History blocks workspace deletion | Compliance history cannot vanish by accident | Deleting history with the workspace | [ADR-0011](../../architecture/decisions/0011-suspended-workspace-recovery-and-archiving.md) |
| Page numbers with totals | Dashboard can show counts and jump to a page | One unbounded list | — |

## Tests that prove it

- [x] Pagination, `action` and `target_type` filters, secret removal, and role rules
- [x] History blocks workspace deletion and survives the actor's deletion

## Where the code is

- Backend endpoints and the event writer: [`backend/apps/accounts/features/audit/`](../../../backend/apps/accounts/features/audit/)
- Backend model: [`backend/apps/accounts/models/audit.py`](../../../backend/apps/accounts/models/audit.py)
- Backend tests: [`backend/apps/accounts/tests/test_audit.py`](../../../backend/apps/accounts/tests/test_audit.py)
- Dashboard Audit tab: [`frontend/src/modules/accounts/features/audit/`](../../../frontend/src/modules/accounts/features/audit/)
- Overview "Recent activity" card: [`frontend/src/modules/accounts/features/workspaces/pages/OverviewPage.tsx`](../../../frontend/src/modules/accounts/features/workspaces/pages/OverviewPage.tsx)
- Dashboard tests: [`frontend/src/modules/accounts/features/audit/__tests__/auditEventsTab.test.tsx`](../../../frontend/src/modules/accounts/features/audit/__tests__/auditEventsTab.test.tsx)

## Related

- Who writes events: [`workspaces.md`](workspaces.md), [`invitations.md`](invitations.md), [`api-keys.md`](api-keys.md)
