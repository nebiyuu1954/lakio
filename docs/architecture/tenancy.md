- **Status:** accepted
- **Last reviewed:** 2026-12-14
- **Owner:** Nebiyu
- **Implementation:** partial

# Tenancy and Permissions

How Lakio keeps every workspace's data separate, and who may do what inside a workspace. The decision is [ADR-0005](decisions/0005-tenancy-model.md); the idea is explained in [concepts](../development/concepts.md#foundations-m0). The scoping helper itself is in [`core/primitives.md`](../features/core/primitives.md).

## Where the workspace comes from

| Surface | The only trusted source | Never trusted |
| :--- | :--- | :--- |
| Dashboard (`/api/*`) | The workspace id in the URL: `/api/workspaces/{workspace_id}/...` | Headers, query parameters, browser storage |
| Public API (`/v1/*`) | The workspace the API key belongs to | Anything in the URL, body, or headers |

Plunk sent the project in a header (`X-Project-Id`), which caused tab mix-ups and races; Lakio does not.

## Four controls that keep data separate

The `.for_workspace()` helper is a convenience, not a lock: code could still skip it. Isolation comes from four controls together:

1. **Scoped reads and writes:** feature selectors and services always use `.for_workspace()`; views and tasks never look rows up directly.
2. **Every id in a request body is looked up inside the workspace,** never across all workspaces, with a test that another workspace's id returns `404`.
3. **Code review** watches for unscoped queries.
4. **Cross-workspace tests** on every endpoint and background task.

### The only allowed unscoped lookups

Places where the workspace is not known yet, or the job spans all workspaces:

| Lookup | Why it is safe |
| :--- | :--- |
| API key authentication, by key hash | The key itself names its workspace |
| Invitation acceptance, by token hash | The invite names its workspace; the user is not a member yet |
| SES feedback events (M2), by SES message id | Only after the AWS signature is verified; every later write is scoped |
| Platform sweeps (expired invites, stuck messages, retention) | They group work by workspace explicitly |

## 404 or 403

- **Another workspace's data, or a workspace you are not in:** `404`. Never `403`, so nobody can learn that an id exists.
- **Your workspace, but your role, key scope, or the workspace state does not allow it:** `403`.
- Both use the standard error format ([`backend/conventions.md`](backend/conventions.md#error-format)).

Every endpoint that accepts a workspace-owned id gets one cross-workspace `404` test.

## Who may do what

Roles live only on the membership: one role per member, exactly one `OWNER` per workspace ([ADR-0008](decisions/0008-workspace-ownership-and-lifecycle.md)). This table is the single home for role permissions; feature files link here.

| Action | Viewer | Developer | Accountant | Admin | Owner |
| :--- | :---: | :---: | :---: | :---: | :---: |
| See workspace overview and usage totals | | | ✅ | ✅ | ✅ |
| See message logs, API logs, Sandbox Inbox | ✅ | ✅ | | ✅ | ✅ |
| Read email bodies and attachment names in the logs ([ADR-0024](decisions/0024-email-bodies-hidden-from-viewers.md)) | | ✅ | | ✅ | ✅ |
| Send email (live or sandbox) | | ✅ | | ✅ | ✅ |
| Add and verify domains; manage webhooks | | ✅ | | ✅ | ✅ |
| Delete domains ([ADR-0018](decisions/0018-sending-domain-ownership-and-removal.md)) | | | | ✅ | ✅ |
| See and override suppressions | | ✅ | | ✅ | ✅ |
| See wallet, ledger, invoices | | | ✅ | ✅ | ✅ |
| Upload receipts, manage billing settings | | | ✅ | ✅ | ✅ |
| List API keys (never the secret) | | ✅ | | ✅ | ✅ |
| Create `sending_access` keys | | ✅ | | ✅ | ✅ |
| Create `full_access` keys; revoke any key | | | | ✅ | ✅ |
| Manage members; see the audit log | | | | ✅ | ✅ |
| Transfer ownership; archive the workspace | | | | | ✅ |

- `ACCOUNTANT` never sees message content, recipients, or keys. `VIEWER` and `DEVELOPER` see delivery logs but not billing; `VIEWER` never sees email bodies.
- Every member sees the workspace name, member count, and key count in settings.
- v2 adds a `MARKETER` role for templates, contacts, and campaigns ([ADR-0009](decisions/0009-p0-delivery-core-scope.md)).
- API keys use scopes instead of roles; the rules are in [ADR-0013](decisions/0013-api-key-lifecycle-scope-and-expiry.md).

## Workspace state and writes

A `SUSPENDED` or `ARCHIVED` workspace stays readable, but changes are refused with `403 WORKSPACE_DISABLED`. While `SUSPENDED`, a short list of recovery actions still works (revoke a key, remove a member, upload a receipt); while `ARCHIVED`, nothing does ([ADR-0011](decisions/0011-suspended-workspace-recovery-and-archiving.md)). Live sending needs `ACTIVE`.

## Background jobs

1. A job carries only `workspace_id` and the object id.
2. The job re-reads the object inside that workspace and checks it still belongs there.
3. Before calling SES, it re-checks in PostgreSQL that the workspace is `ACTIVE`. Sandbox jobs never call SES.
4. Workers never trust a cache for tenancy or workspace state. Plunk's 60-second cache let revoked keys keep working; Lakio accepts the slower lookup.
5. Jobs are queued only after the database commit ([ADR-0006](decisions/0006-background-jobs.md)).

## Automatic check

A test walks every database model: every model with a `workspace` link must use the scoping base, and every model using the base must have the link. It then creates rows in two workspaces and checks each sees only its own.
