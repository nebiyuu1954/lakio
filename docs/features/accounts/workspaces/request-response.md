- **Status:** accepted
- **Last reviewed:** 2026-12-02
- **Owner:** unassigned

# Workspaces & Ownership — JSON Request / Response Scenarios

## 1. Create Workspace (`POST /api/workspaces`) & Suspension Guard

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

**Response (`201 Created`):**
```json
{
  "id": "b4c1d2e3-4411-489a-8c22-112233445566",
  "name": "AddisPay OTP",
  "status": "SANDBOX",
  "suspended_reason": null,
  "billing_email": "finance@fintech.et",
  "role": "OWNER",
  "member_count": 1,
  "api_key_count": 0,
  "created_at": "2026-12-02T13:45:00Z",
  "updated_at": "2026-12-02T13:45:00Z"
}
```

**Blocked when user belongs to a `SUSPENDED` workspace (`403 Forbidden`):**
```json
{
  "code": "SUSPENDED_WORKSPACE_EXISTS",
  "message": "Cannot create a new workspace while another workspace you belong to is suspended.",
  "details": {},
  "request_id": "11111111-aaaa-4bbb-8ccc-222222222222"
}
```

## 2. Remove Member While `SUSPENDED` (`DELETE /api/workspaces/{id}/members/{member_id}`)

**Request:**
```http
DELETE /api/workspaces/b4c1d2e3-4411-489a-8c22-112233445566/members/55555555-6666-4777-8888-999999999999
Content-Type: application/json
X-CSRFToken: <csrf-token>

{
  "revoke_key_ids": ["77777777-8888-4999-8aaa-bbbbbbbbbbbb"]
}
```

**Response (`200 OK`):**
```json
{
  "removed_member_id": "55555555-6666-4777-8888-999999999999",
  "revoked_key_ids": ["77777777-8888-4999-8aaa-bbbbbbbbbbbb"]
}
```

## 3. Transfer Ownership & Archive Workspace

**`POST /api/workspaces/{id}/transfer-ownership` -> `200 OK`:**
```json
{
  "workspace_id": "b4c1d2e3-4411-489a-8c22-112233445566",
  "new_owner_member_id": "88888888-1111-4222-8333-444444444444",
  "previous_owner_role": "ADMIN"
}
```

**`POST /api/workspaces/{id}/archive` -> `200 OK`:**
```json
{
  "id": "b4c1d2e3-4411-489a-8c22-112233445566",
  "status": "ARCHIVED",
  "revoked_api_keys_count": 1,
  "revoked_invitations_count": 1
}
```

**`DELETE /api/auth/me` blocked for active `OWNER` (`409 Conflict`):**
```json
{
  "code": "OWNER_OF_ACTIVE_WORKSPACES",
  "message": "Transfer ownership or archive your active workspaces before deleting your account.",
  "details": {
    "workspace_ids": ["b4c1d2e3-4411-489a-8c22-112233445566"]
  },
  "request_id": "99999999-aaaa-4bbb-8ccc-000000000000"
}
```
