- **Status:** accepted
- **Last reviewed:** 2026-12-02
- **Owner:** unassigned

# Workspace Invitations (`accounts/features/invitations/`)

Implements consent-based, HMAC-hashed, single-use team invitations ([views.py](../../../../backend/apps/accounts/features/invitations/views.py), [services.py](../../../../backend/apps/accounts/features/invitations/services.py)).

## What This Feature Does

1. **`POST /api/workspaces/{workspace_id}/invitations` (`OWNER`/`ADMIN`):**
   - Normalizes recipient email (`local@domain` lowercase trimmed) and rejects existing workspace members (`409 ALREADY_WORKSPACE_MEMBER`).
   - Inside `transaction.atomic()`, auto-revokes any expired open invites (`expires_at <= now`) for `(workspace, email)` so re-inviting succeeds cleanly under `uniq_open_invite_workspace_email_ci`, while rejecting active open duplicates (`409 INVITATION_ALREADY_OPEN`).
   - Generates `secrets.token_urlsafe(32)`, stores only `HMAC-SHA256(SERVER_PEPPER, raw_token)` in `token_hash` via `core.crypto`, logs `invitation.created`, and sends `{FRONTEND_URL}/accept-invite?token=<raw>` via `transaction.on_commit()`.
2. **`GET /api/workspaces/{workspace_id}/invitations` & `DELETE /api/workspaces/{workspace_id}/invitations/{invitation_id}`:**
   - Lists or revokes workspace invitations (`OWNER`/`ADMIN`, returning `404` on foreign workspace/invitation IDs and `409` if already accepted). Never exposes `token_hash`.
3. **`POST /api/invitations/accept` (Verified Authenticated User + CSRF):**
   - Hashes the presented token against active configured peppers, locks the matching `WorkspaceInvitation` via `select_for_update()`, rejects expired/revoked/used tokens (`400 INVALID_INVITATION_TOKEN`), requires `user.email == invitation.email` (`403 INVITATION_EMAIL_MISMATCH`), rejects disabled workspaces (`403 WORKSPACE_DISABLED`), creates `WorkspaceMembership`, stamps `accepted_at`, and logs `invitation.accepted`.

## Decisions & Rejected Alternatives

| Decision | Why We Chose It | Rejected Alternative |
| :--- | :--- | :--- |
| **Tokenized email invitations with recipient match** | Supports pre-registration teammates and prevents unauthorized link forwarding or silent workspace adds. | **Plunk's `POST /projects/:id/members`** (adds existing accounts immediately without consent). |
| **`HMAC-SHA256(SERVER_PEPPER, raw_token)`** | DB leaks cannot hijack pending invitations; `core.crypto` supports pepper rotation. | **Plaintext token column.** |
