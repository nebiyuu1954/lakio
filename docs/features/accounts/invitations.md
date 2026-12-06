- **Status:** accepted
- **Last reviewed:** 2026-12-06
- **Owner:** Nebiyu
- **Implementation:** implemented
- **Milestone:** M0

# Feature: Invitations (`accounts`)

## What it does

Lets an `OWNER` or `ADMIN` invite someone to a workspace by email with a chosen role. The invitee gets a one-time link and joins only by accepting it while logged in with that same email address. Nobody is ever added to a workspace without agreeing.

## Who can use it

Session cookie + CSRF token. Role rules are in the [role table](../../architecture/tenancy.md#who-may-do-what); for this feature:

| Action | Who |
| :--- | :--- |
| Create, list, revoke invitations | `OWNER`, `ADMIN` of that workspace |
| Accept an invitation | Any logged-in user with a **verified** email that matches the invite |

## Needs (dependencies)

| From | What it needs | Why |
| :--- | :--- | :--- |
| `auth` | A logged-in, verified user | Only the real inbox owner can accept |
| `workspaces` | Membership creation; workspace state | Accepting creates a membership; disabled workspaces cannot gain members |
| `core` | The keyed hashing helper and peppers | Tokens are stored only as hashes |
| `audit` | Record events in the same transaction | History of who invited whom |
| Email sending | Deliver the invite link | Sent only after the database commit |

## Inputs

| Endpoint | Purpose |
| :--- | :--- |
| `POST /api/workspaces/{id}/invitations` | Invite an email with a role (`ADMIN`, `DEVELOPER`, `ACCOUNTANT`, or `VIEWER`; never `OWNER`) |
| `GET /api/workspaces/{id}/invitations` | List invitations (never shows tokens) |
| `DELETE /api/workspaces/{id}/invitations/{invitation_id}` | Revoke a pending invite (doing it twice is harmless) |
| `POST /api/invitations/accept` | Join using the token from the email |

Example: `POST /api/workspaces/{id}/invitations`

    { "email": "Selam@Fintech.ET", "role": "ACCOUNTANT" }

## Outputs

| Kind | What |
| :--- | :--- |
| HTTP response | The invite (email lowercased, role, inviter, `expires_at`); accepting returns the workspace and role |
| Email | A link to `/accept-invite?token=…`, valid **7 days** (configurable) |
| Data written | `WorkspaceInvitation`; on accept, a `WorkspaceMembership` |
| Audit events | `invitation.created`, `invitation.revoked`, `invitation.accepted` |

Example response (`201`):

    { "id": "0a1b…", "email": "selam@fintech.et", "role": "ACCOUNTANT",
      "invited_by_email": "abebe.k@fintech.et", "expires_at": "2026-12-09T13:45:00Z",
      "accepted_at": null, "revoked_at": null }

## Data it owns

**`WorkspaceInvitation`**

| Field | Meaning |
| :--- | :--- |
| `workspace` | Where the invitee will join; invites are deleted with the workspace |
| `email` | Invitee address, lowercased |
| `role` | Role granted on acceptance; never `OWNER` |
| `token_hash` | Keyed hash of the one-time token; the token itself is never stored |
| `invited_by` | Who sent it; kept empty if that user is deleted |
| `expires_at` | When the link stops working |
| `accepted_at`, `revoked_at` | When it was used or cancelled |

**Database rule:** at most one *open* invite (not accepted, not revoked) per email per workspace, ignoring letter case. Old accepted and revoked invites stay as history. Because an expired invite still counts as "open" to that rule, creating a new invite first marks any expired open invite for the same email as revoked, in the same transaction.

## State changes

| From | To | Triggered by |
| :--- | :--- | :--- |
| — | Open | Create |
| Open | Accepted | Accept with a valid token, before expiry, matching email |
| Open | Revoked | Revoke; archiving the workspace; a new invite replacing an expired one |
| Open | Expired | Time passes (`expires_at`); the token stops working |

## Failure cases

| What goes wrong | What the caller sees | What the system does |
| :--- | :--- | :--- |
| Invitee is already a member | `409 ALREADY_WORKSPACE_MEMBER` | Nothing |
| An open invite already exists for that email | `409 INVITATION_ALREADY_OPEN` | Nothing |
| Revoking an accepted invite | `409 INVITATION_ALREADY_ACCEPTED` | Nothing |
| Token unknown, used, revoked, or expired | `400 INVALID_INVITATION_TOKEN` | Nothing |
| Logged-in email differs from the invite | `403 INVITATION_EMAIL_MISMATCH` | Nothing; stops forwarded links |
| Accepting user's email not verified | `403 EMAIL_NOT_VERIFIED` | Nothing |
| Workspace is suspended or archived | `403 WORKSPACE_DISABLED` | Nothing |
| Invitation or workspace from elsewhere | `404 NOT_FOUND` | Reveals nothing |

## Security and tenancy

- Accepting is one of the few lookups that are not workspace-scoped, because the user is not a member yet; the token hash itself identifies the invite ([`tenancy.md`](../../architecture/tenancy.md#the-only-allowed-unscoped-lookups)).
- A leaked database cannot be used to accept invites: only hashes are stored, keyed with a server secret that supports rotation.
- The acceptance locks the invite row, so two clicks cannot create two memberships.
- Security checklist items: tokens, tenancy, email binding ([`../../development/security-guidelines.md`](../../development/security-guidelines.md)).

## How it works (concepts)

- **Hashing with a pepper:** [concepts](../../development/concepts.md#foundations-m0). The same method protects API keys.
- **Side effects after commit:** [concepts](../../development/concepts.md#sending-m1). The invite email is sent only once the invite is saved.
- **Row locking:** [concepts](../../development/concepts.md#money-m4). Accepting locks the invite while it creates the membership.

## Decisions and rejected alternatives

| Decision | Why | Rejected alternatives | Record |
| :--- | :--- | :--- | :--- |
| Email invite with a token, accepted by the matching user | Consent; works for people without an account yet; stops forwarded links | Plunk's direct "add member" (no consent) | — |
| Store only a keyed hash of the token | A database leak cannot hijack pending invites | Plaintext token | [ADR-0007](../../architecture/decisions/0007-api-key-lookup-and-sandbox-keys.md) (same method as keys) |
| One open invite per email, history kept | No duplicate links; full record | Deleting old invites | — |

## Tests that prove it

- [x] Create and accept; the stored token is a hash, never the raw token
- [x] Email mismatch, expiry, auto-revoking an expired invite on re-invite, and disabled workspaces
- [x] List and revoke follow role rules; other workspaces return `404`
- [x] Database rule: one open invite per email per workspace

## Where the code is

- Backend endpoints and rules: [`backend/apps/accounts/features/invitations/`](../../../backend/apps/accounts/features/invitations/)
- Backend model: [`backend/apps/accounts/models/invitation.py`](../../../backend/apps/accounts/models/invitation.py)
- Backend tests: [`backend/apps/accounts/tests/test_invitations.py`](../../../backend/apps/accounts/tests/test_invitations.py)
- Dashboard invite dialog, pending list, and accept page: [`frontend/src/modules/accounts/features/invitations/`](../../../frontend/src/modules/accounts/features/invitations/)
- Dashboard tests: [`frontend/src/modules/accounts/features/invitations/__tests__/acceptInvite.test.tsx`](../../../frontend/src/modules/accounts/features/invitations/__tests__/acceptInvite.test.tsx)

## Related

- Members and roles: [`workspaces.md`](workspaces.md)
- Frontend accept page: [`../../architecture/frontend/auth-and-routing.md`](../../architecture/frontend/auth-and-routing.md)
