- **Status:** accepted
- **Last reviewed:** 2026-12-02
- **Owner:** unassigned

# Workspace Invitations — JSON Request / Response Scenarios

## 1. Create Invitation (`POST /api/workspaces/{workspace_id}/invitations`)

**Request:**
```json
{
  "email": "Selam@Fintech.ET",
  "role": "ACCOUNTANT"
}
```

**Response (`201 Created`):**
```json
{
  "id": "0a1b2c3d-4e5f-4678-9abc-def012345678",
  "email": "selam@fintech.et",
  "role": "ACCOUNTANT",
  "invited_by_email": "abebe.k@fintech.et",
  "expires_at": "2026-12-09T13:45:00Z",
  "accepted_at": null,
  "revoked_at": null,
  "created_at": "2026-12-02T13:45:00Z"
}
```

## 2. Accept Invitation (`POST /api/invitations/accept`)

**Request:**
```json
{
  "token": "<raw-token-from-email>"
}
```

**Response (`200 OK`):**
```json
{
  "workspace_id": "b4c1d2e3-4411-489a-8c22-112233445566",
  "workspace_name": "AddisPay OTP",
  "role": "ACCOUNTANT",
  "accepted_at": "2026-12-02T13:47:00Z"
}
```

**Email mismatch (`403 Forbidden`):**
```json
{
  "code": "INVITATION_EMAIL_MISMATCH",
  "message": "This invitation was issued to a different email address.",
  "details": {},
  "request_id": "44444444-aaaa-4bbb-8ccc-555555555555"
}
```
