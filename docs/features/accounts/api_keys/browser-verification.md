- **Status:** draft
- **Last reviewed:** 2026-12-04
- **Owner:** Nebiyu

# API Keys — Browser Verification Checklist

This is an optional manual browser checklist for the API Keys tab. Automated acceptance is the API endpoint suite in `backend/apps/accounts/tests/test_api_keys.py` plus the component tests in `frontend/src/modules/accounts/features/api_keys/__tests__/`; this checklist only catches visual or cross-browser regressions.

**Current status:** not yet executed.

## Environment

Record these before starting so the result is reproducible:

| Field | Value |
| :--- | :--- |
| Date | |
| Tester | |
| Browser / version | |
| Viewport | Desktop + 390 px mobile width |
| Frontend URL | |
| Backend settings | Local Docker PostgreSQL |
| Workspace ID | |
| Workspace status | |
| Role under test | |

## Preconditions

1. The root `python check.py` one-command check is green (backend gates + `frontend/npm run check`).
2. Backend and Vite dev server are running against the local Docker PostgreSQL database.
4. You can log in as an `OWNER`, an `ADMIN`, a `DEVELOPER`, a `VIEWER`, and an `ACCOUNTANT` (or can change a test member's role).
5. You have at least one `SANDBOX`, one `ACTIVE`, one `SUSPENDED`, and one `ARCHIVED` workspace available for testing.

## Checklist

Mark each row `PASS`, `FAIL`, or `BLOCKED`. For a failure, add the observed result, screenshot path, and console/network error.

| # | Case | Steps | Expected | Result |
| :---: | :--- | :--- | :--- | :--- |
| 1 | Owner creates a `lk_test_` key | Log in as `OWNER`; Settings -> API Keys; Create key; name it; environment `TEST`; scope `sending_access`; submit. | `201`; one-time secret starts with `lk_test_`; copy button works; key appears in the list; secret is not shown again after closing. | |
| 2 | Owner creates a `lk_live_` key | Repeat case 1 with environment `LIVE`. | Secret starts with `lk_live_`; environment badge says `lk_live_`; key appears in the list. | |
| 3 | Both scopes are allowed | Create a key with both `sending_access` and `full_access`. | `201`; list shows both scopes; no validation error. | |
| 4 | Developer can create but cannot revoke | Log in as `DEVELOPER`; open API Keys. | Tab is visible; `sending_access` is selectable; `full_access` is disabled; Create succeeds for `sending_access`; every Revoke button is disabled. | |
| 5 | Viewer and Accountant cannot see the tab | Log in as `VIEWER`, then `ACCOUNTANT`; open Settings. | API Keys tab is absent; direct URL does not render the tab. | |
| 6 | Suspended workspace | Open a `SUSPENDED` workspace as `OWNER`. | Create is disabled with the suspension message; revoke remains available for an existing key; revoke returns `204`. | |
| 7 | Archived workspace is read-only | Open an `ARCHIVED` workspace as `OWNER`. | API Keys tab is visible; existing keys are listed; Create is disabled; Revoke is disabled; message says keys are read-only. Direct `GET /api/workspaces/{id}/api-keys` returns `200`; direct `DELETE` returns `403 WORKSPACE_DISABLED`. | |
| 8 | Expiry choices and expired state | Create keys with no expiry, `30` days, and a custom count. Seed one key with `expires_at` in the past (admin/shell) and reload. | Selector offers No expiry (default), 30, 60, 90, and Custom…; no-expiry row shows `Never`; expired row shows `Expired`, not `Active`; authentication fails with `401 INVALID_API_KEY`. | |
| 9 | One-time secret close guard | Create a key; try to close the dialog with Esc, outside click, and the browser back button before copying. | Dialog warns that the secret will be lost or requires an explicit "I copied it" confirmation. Current code closes freely; record the gap. | |
| 10 | Base-path-aware team URL | Deploy or serve the SPA under a non-root base path (for example `/app/`). Open Team & Invites; trigger the role-change success toast; copy the link. | Copied URL includes the base path and resolves to the correct team page. Current code uses `window.location.origin`; record the gap. | |
| 11 | Runtime role parser | Load a workspace response with an unknown role string (mock or fixture). | UI does not crash; unknown role is treated as no permissions; no unsafe `as WorkspaceRole` assumption. | |
| 12 | Session and CSRF | Create and revoke a key through the real UI with CSRF enforcement enabled. | Both writes succeed; no CSRF error; session remains valid. | |
| 13 | Mobile width | Open the API Keys tab at 390 px width. | Table scrolls or stacks without overlapping actions; Create and Revoke remain usable. | |
| 14 | Audit trail | After create and revoke, open Settings -> Audit Trail as `OWNER`/`ADMIN`. Try a denied `DEVELOPER` revoke and a `SUSPENDED` create. | `api_key.created`, `api_key.revoked`, `api_key.create_denied`, and `api_key.revoke_denied` rows exist; metadata contains safe context but no secret or hash. | |

## Sign-Off

- [ ] All P0 cases pass, or every failure has a linked issue.
- [ ] The result is attached to the API Keys feature doc or `PLAN.md`.
- [ ] `PLAN.md` no longer claims the tab is browser-unverified.
- [ ] Date and environment are recorded above.

**Sign-off:** ____________________  **Date:** ____________________
