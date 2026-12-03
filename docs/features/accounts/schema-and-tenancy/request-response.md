- **Status:** draft
- **Last reviewed:** 2026-11-30
- **Owner:** unassigned

> **Scope Note (`[Planned — Endpoints Implemented in Feats 1B–1D]`):** Feat 1A implements the PostgreSQL models, constraints, `WorkspaceScopedMixin`, `RequestIDMiddleware`, and DRF error envelope. The HTTP routes below are target JSON contracts for **Feats 1B–1D** (and `mail` in Feat 2) exercising these Feat 1A models.

# `accounts` Schema & Tenancy — Target JSON Scenarios

---

## 1. User Registration & Case-Insensitive Email (`Feat 1B`)

**Request:**
```http
POST /api/auth/register
Content-Type: application/json
X-CSRFToken: <csrf-token>

{
  "email": "Abebe.K@Fintech.ET",
  "password": "StrongPassword123!",
  "terms_version": "2026-11"
}
```

**Response (`201 Created` — `User.email` normalized to `"abebe.k@fintech.et"`):**
```json
{
  "id": "6f7e8d9c-1122-4433-8899-aabbccddeeff",
  "email": "abebe.k@fintech.et",
  "email_verified_at": null,
  "terms_accepted_at": "2026-11-30T10:15:00Z",
  "terms_version": "2026-11"
}
```

**Duplicate Case-Variant Registration (`ABEBE.K@fintech.et` blocked by `uniq_user_email_ci` -> `400`):**
```json
{
  "code": "VALIDATION_ERROR",
  "message": "Request validation failed.",
  "details": {
    "email": ["A user with this email already exists."]
  },
  "request_id": "4a112233-4455-4666-8777-8899aabbccdd"
}
```

---

## 2. Create Workspace (`SANDBOX` Default + Single `OWNER`) (`Feat 1C`)

**Request:**
```http
POST /api/workspaces
Content-Type: application/json
X-CSRFToken: <csrf-token>

{
  "name": "AddisPay OTP",
  "billing_email": "finance@fintech.et"
}
```

**Response (`201 Created` — creates `Workspace(status="SANDBOX")` + `WorkspaceMembership(role="OWNER")` atomically):**
```json
{
  "id": "b4c1d2e3-4411-489a-8c22-112233445566",
  "name": "AddisPay OTP",
  "status": "SANDBOX",
  "suspended_reason": null,
  "billing_email": "finance@fintech.et",
  "role": "OWNER",
  "created_at": "2026-11-30T10:16:00Z"
}
```

---

## 3. Team Invitation & Duplicate Open-Invite Guard (`Feat 1C`)

**Request:**
```http
POST /api/workspaces/b4c1d2e3-4411-489a-8c22-112233445566/invitations
Content-Type: application/json
X-CSRFToken: <csrf-token>

{
  "email": "Selam@Fintech.ET",
  "role": "ACCOUNTANT"
}
```

**Response (`201 Created` — stores `HMAC-SHA256` `token_hash`; raw token emailed, never persisted):**
```json
{
  "id": "0a1b2c3d-4e5f-4678-9abc-def012345678",
  "email": "selam@fintech.et",
  "role": "ACCOUNTANT",
  "expires_at": "2026-12-07T10:17:00Z",
  "accepted_at": null,
  "revoked_at": null,
  "created_at": "2026-11-30T10:17:00Z"
}
```

**Duplicate Open Invite (`uniq_open_invite_workspace_email_ci` -> `409 Conflict`):**
```json
{
  "code": "INVITATION_ALREADY_OPEN",
  "message": "An active invitation already exists for selam@fintech.et in this workspace.",
  "details": {
    "email": "selam@fintech.et"
  },
  "request_id": "12345678-9abc-4def-8012-3456789abcde"
}
```

---

## 4. Scoped API Keys (`lk_test_` / `lk_live_`) One-Time Reveal vs. List (`Feat 1D`)

**Create Sandbox Key Request:**
```http
POST /api/workspaces/b4c1d2e3-4411-489a-8c22-112233445566/api-keys
Content-Type: application/json
X-CSRFToken: <csrf-token>

{
  "name": "Local Dev Sandbox",
  "environment": "TEST",
  "scopes": ["sending_access"]
}
```

**Create Response (`201 Created` — raw secret shown once; Postgres stores `key_hash`, `pepper_version=1`, non-unique `prefix`):**
```json
{
  "id": "11111111-2222-3333-4444-555555555555",
  "name": "Local Dev Sandbox",
  "environment": "TEST",
  "prefix": "lk_test_a1b2c3d4",
  "scopes": ["sending_access"],
  "secret": "lk_test_a1b2c3d4e5f60718293a4b5c6d7e8f90",
  "expires_at": null,
  "created_at": "2026-11-30T10:20:00Z"
}
```

**List API Keys Response (`GET .../api-keys` -> `200 OK`, never exposes `secret` or `key_hash`):**
```json
[
  {
    "id": "11111111-2222-3333-4444-555555555555",
    "name": "Local Dev Sandbox",
    "environment": "TEST",
    "prefix": "lk_test_a1b2c3d4",
    "scopes": ["sending_access"],
    "last_used_at": null,
    "expires_at": null,
    "revoked_at": null,
    "created_at": "2026-11-30T10:20:00Z"
  }
]
```

---

## 5. `SUSPENDED` Workspace Write Block vs. Recovery Allowlist (`ADR-0011`, `Feat 1C–1D`)

**Blocked write while `Workspace.status == "SUSPENDED"` (`403`):**
```json
{
  "code": "WORKSPACE_DISABLED",
  "message": "Workspace is suspended or archived.",
  "details": {
    "status": "SUSPENDED",
    "suspended_reason": "PAYMENT_FAILED"
  },
  "request_id": "5a91c0d2-8e4f-41b3-b2e1-0987654321ab"
}
```

**Allowed remediation while `SUSPENDED` (`DELETE .../api-keys/<id>` with `allow_when_suspended=True` -> `204 No Content`), writing an `AuditEvent` (`on_delete=PROTECT`):**
```json
// AuditEvent row stored in PostgreSQL
{
  "action": "api_key.revoked",
  "target_type": "ApiKey",
  "target_id": "11111111-2222-3333-4444-555555555555",
  "metadata": {
    "prefix": "lk_test_a1b2c3d4",
    "during_status": "SUSPENDED"
  }
}
```
