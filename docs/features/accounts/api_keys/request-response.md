- **Status:** accepted
- **Last reviewed:** 2026-12-04
- **Owner:** Nebiyu

# Scoped API Keys — Request / Response Scenarios

Canonical JSON contracts for `accounts/features/api_keys/` (see [overview.md](overview.md)). All success responses use the standard DRF renderer; every failure uses the `{code, message, details, request_id}` envelope.

> **Implementation status (2026-12-04):** Implemented. `expires_in_days` is optional, `ADMIN`/`OWNER` revoke authority is enforced, and denied management attempts write audit rows. Endpoint coverage lives in `backend/apps/accounts/tests/test_api_keys.py`.

## 1. Create a Sandbox Key (`lk_test_`) with a 30-day expiry — `201 Created`

```http
POST /api/workspaces/b4c1d2e3-4411-489a-8c22-112233445566/api-keys
Content-Type: application/json
X-CSRFToken: <csrf-token>

{
  "name": "Local Dev Sandbox",
  "environment": "TEST",
  "scopes": ["sending_access"],
  "expires_in_days": 30
}
```

```json
{
  "id": "11111111-2222-3333-4444-555555555555",
  "name": "Local Dev Sandbox",
  "environment": "TEST",
  "prefix": "lk_test_a1b2c3d4",
  "scopes": ["sending_access"],
  "created_by_email": "selam@fintech.et",
  "secret": "lk_test_a1b2c3d4e5f60718293a4b5c6d7e8f90",
  "created_at": "2026-12-03T10:20:00Z",
  "last_used_at": null,
  "expires_at": "2027-01-02T10:20:00Z",
  "revoked_at": null,
  "revoked_by_email": null
}
```

- `secret` is 40 characters (`lk_test_` + 32 hex) and is returned **once**; PostgreSQL stores only `key_hash` with `pepper_version`.
- `prefix` is the first 16 characters and is intentionally **non-unique**.
- `name` is trimmed (`"  Local Dev Sandbox  "` -> `"Local Dev Sandbox"`), and duplicate `scopes` collapse (`["sending_access", "sending_access"]` -> `["sending_access"]`).

### Expiry choices

| `expires_in_days` | Result |
| :--- | :--- |
| omitted | `expires_at` is `null`; the key never expires (default). |
| `null` | Same as omitted. |
| `30`, `60`, `90`, or any integer `1`–`3650` | Server sets `expires_at = created_at + days`. |

The dashboard exposes **No expiry (default)**, **30 days**, **60 days**, **90 days**, and **Custom…** (a whole number from `1` to `3650`). Clients never send `expires_at`.

No-expiry default:

```json
{
  "name": "Internal Worker",
  "environment": "LIVE",
  "scopes": ["sending_access"]
}
```

```json
{
  "expires_at": null
}
```

## 2. List Keys (`200 OK`, never exposes `secret` or `key_hash`)

```http
GET /api/workspaces/b4c1d2e3-4411-489a-8c22-112233445566/api-keys
```

```json
[
  {
    "id": "11111111-2222-3333-4444-555555555555",
    "name": "Local Dev Sandbox",
    "environment": "TEST",
    "prefix": "lk_test_a1b2c3d4",
    "scopes": ["sending_access"],
    "created_by_email": "selam@fintech.et",
    "created_at": "2026-12-03T10:20:00Z",
    "last_used_at": null,
    "expires_at": null,
    "revoked_at": null,
    "revoked_by_email": null
  }
]
```

Revoked keys stay in the list with `revoked_at` set so the dashboard keeps its key history.

## 3. Revoke a Key (`204 No Content`, idempotent)

```http
DELETE /api/workspaces/b4c1d2e3-4411-489a-8c22-112233445566/api-keys/11111111-2222-3333-4444-555555555555
X-CSRFToken: <csrf-token>
```

```http
204 No Content
```

- Repeating the same `DELETE` returns `204` again without writing a second `AuditEvent`.
- The response also decrements the workspace's `api_key_count` (`GET /api/workspaces/{id}`), which only counts non-revoked, non-expired keys.

Audit row written in the same transaction as the revoke:

```json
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

## 4. `403 INSUFFICIENT_ROLE` — `full_access` create or any revoke by `DEVELOPER`

`DEVELOPER` requesting a `full_access` key:

```json
{
  "code": "INSUFFICIENT_ROLE",
  "message": "Only workspace OWNERs and ADMINs may issue full_access API keys.",
  "details": { "required_roles": ["ADMIN", "OWNER"] },
  "request_id": "8f14e45f-ceea-467f-a1dc-3d3b1a1b2c3d"
}
```

The same `403 INSUFFICIENT_ROLE` applies when a `DEVELOPER` tries to revoke any key, including a `sending_access` key it created ([ADR-0013](../../../architecture/decisions/0013-api-key-lifecycle-scope-and-expiry.md) decision 5):

```json
{
  "code": "INSUFFICIENT_ROLE",
  "message": "Only workspace OWNERs and ADMINs may revoke API keys.",
  "details": { "required_roles": ["ADMIN", "OWNER"] },
  "request_id": "1c9f4e2a-7b3d-4a61-9c8e-5d2f0a7b6c41"
}
```

## 5. `403 PERMISSION_DENIED` — `VIEWER` / `ACCOUNTANT`

```json
{
  "code": "PERMISSION_DENIED",
  "message": "You do not have permission to perform this action.",
  "details": {},
  "request_id": "c9f0f895-fb98-4b3f-9d0f-2c9a1d5e6b70"
}
```

## 6. `404 NOT_FOUND` — foreign workspace or foreign key ID

```json
{
  "code": "NOT_FOUND",
  "message": "API key not found.",
  "details": {},
  "request_id": "a6b7c8d9-0e1f-4a2b-8c3d-4e5f6a7b8c9d"
}
```

Cross-tenant IDs never return `403` ([ADR-0005](../../../architecture/decisions/0005-tenancy-model.md)); a key in another workspace is indistinguishable from a key that does not exist.

## 7. `403 WORKSPACE_DISABLED` — `SUSPENDED` create / `ARCHIVED` writes

Creating a key while `SUSPENDED` (revoking the existing key still returns `204`):

```json
{
  "code": "WORKSPACE_DISABLED",
  "message": "Workspace is suspended or archived.",
  "details": { "status": "SUSPENDED", "suspended_reason": "PAYMENT_FAILED" },
  "request_id": "5a91c0d2-8e4f-41b3-b2e1-0987654321ab"
}
```

Once `ARCHIVED`, the same `403 WORKSPACE_DISABLED` is returned for `POST` and `DELETE`. `GET` remains `200 OK` and returns the read-only key list ([ADR-0013](../../../architecture/decisions/0013-api-key-lifecycle-scope-and-expiry.md) decision 1):

```http
GET /api/workspaces/b4c1d2e3-4411-489a-8c22-112233445566/api-keys
```

```json
[
  {
    "id": "11111111-2222-3333-4444-555555555555",
    "name": "Local Dev Sandbox",
    "environment": "TEST",
    "prefix": "lk_test_a1b2c3d4",
    "scopes": ["sending_access"],
    "created_by_email": "selam@fintech.et",
    "created_at": "2026-12-03T10:20:00Z",
    "last_used_at": null,
    "expires_at": null,
    "revoked_at": null,
    "revoked_by_email": null
  }
]
```

## 8. `400 VALIDATION_ERROR` — bad payload or expiry

```json
{
  "code": "VALIDATION_ERROR",
  "message": "Request validation failed.",
  "details": {
    "environment": ["\"PROD\" is not a valid choice."],
    "scopes": ["This list may not be empty."]
  },
  "request_id": "d41d8cd9-8f00-4204-a980-0998ecf8427e"
}
```

`expires_in_days` must be an integer from `1` to `3650`; `0`, negatives, and values above `3650` are rejected:

```json
{
  "code": "VALIDATION_ERROR",
  "message": "Request validation failed.",
  "details": {
    "expires_in_days": ["Ensure this value is greater than or equal to 1."]
  },
  "request_id": "2f7c1a90-6d4e-4b83-9a15-0e8d3c2b7f64"
}
```

Both `sending_access` and `full_access` are valid, and a key may carry both. `full_access` is a superset of `sending_access`; sending checks accept either scope ([ADR-0013](../../../architecture/decisions/0013-api-key-lifecycle-scope-and-expiry.md) decision 3).

## 9. `401 INVALID_API_KEY` — bearer plane `/v1/*`

```http
GET /v1/emails
Authorization: Bearer lk_live_0123456789abcdef0123456789abcdef
```

Unknown, revoked, expired, and malformed keys all return the same failure (with a `WWW-Authenticate: Bearer realm="Lakio"` challenge):

```json
{
  "code": "INVALID_API_KEY",
  "message": "Invalid API key.",
  "details": {},
  "request_id": "e0f1a2b3-c4d5-4e6f-8a9b-0c1d2e3f4a5b"
}
```

A bearer token without the `lk_live_` / `lk_test_` prefix (for example `pk_live_...`) is rejected the same way. Requests with no `Authorization` header, or a non-`Bearer` scheme, fall through to the next authenticator instead of failing.

A successfully authenticated `SUSPENDED` workspace key still authenticates, and its context reports the blocked state:

```json
{
  "workspace_id": "b4c1d2e3-4411-489a-8c22-112233445566",
  "status": "SUSPENDED",
  "suspended_reason": "PAYMENT_FAILED",
  "is_disabled": true,
  "role": null
}
```

## 10. Denied management audit rows

Denied create attempts write `api_key.create_denied`; denied revoke attempts write `api_key.revoke_denied`. The original `403` response is unchanged. Example rows:

```json
{
  "action": "api_key.create_denied",
  "target_type": "ApiKey",
  "metadata": {
    "reason": "INSUFFICIENT_ROLE",
    "during_status": "ACTIVE",
    "required_roles": ["ADMIN", "OWNER"],
    "requested_environment": "LIVE",
    "requested_scopes": ["full_access"]
  }
}
```

```json
{
  "action": "api_key.revoke_denied",
  "target_type": "ApiKey",
  "metadata": {
    "reason": "WORKSPACE_DISABLED",
    "during_status": "ARCHIVED",
    "requested_key_id": "11111111-2222-3333-4444-555555555555"
  }
}
```

Metadata never contains `secret`, `key_hash`, or bearer tokens. Failed bearer authentication has no resolved workspace, so it is not written to `AuditEvent`; it uses separate structured security logging when `/v1/*` ships ([ADR-0013](../../../architecture/decisions/0013-api-key-lifecycle-scope-and-expiry.md) decision 9).
