- **Status:** accepted
- **Last reviewed:** 2026-12-02
- **Owner:** unassigned

# Audit Trail — JSON Request / Response Scenarios

## List Workspace Audit Events (`GET /api/workspaces/{workspace_id}/audit-events`)

**Request:**
```http
GET /api/workspaces/b4c1d2e3-4411-489a-8c22-112233445566/audit-events?page=1&page_size=25&action=workspace.archived
```

**Response (`200 OK`):**
```json
{
  "count": 1,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": "99999999-1111-4222-8333-444444444444",
      "actor_id": "6f7e8d9c-1122-4433-8899-aabbccddeeff",
      "actor_email": "abebe.k@fintech.et",
      "action": "workspace.archived",
      "target_type": "Workspace",
      "target_id": "b4c1d2e3-4411-489a-8c22-112233445566",
      "metadata": {
        "previous_status": "ACTIVE",
        "revoked_api_keys_count": 2,
        "revoked_invitations_count": 1
      },
      "created_at": "2026-12-02T13:50:00Z"
    }
  ]
}
```
