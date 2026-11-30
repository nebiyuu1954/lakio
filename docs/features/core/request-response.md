- **Status:** accepted
- **Last reviewed:** 2026-11-30
- **Owner:** unassigned

# Core Primitives — JSON Request & Response Scenarios

Every DRF endpoint in Lakio uses `RequestIDMiddleware` (`X-Request-ID`) and `custom_exception_handler` so callers always receive the canonical `{code, message, details, request_id}` error envelope.

---

## 1. Request Correlation Header (`X-Request-ID`)

- **Valid UUID supplied by caller** (`X-Request-ID: 8F14E45F-EAAB-4C1B-9A21-6C7F3B9210AA`): normalized to lowercase (`8f14e45f-eaab-4c1b-9a21-6c7f3b9210aa`) and echoed in both the `X-Request-ID` response header and JSON `request_id`.
- **Missing or invalid header** (e.g. `X-Request-ID: <script>bad`): ignored and replaced with a freshly generated UUIDv4 string.

---

## 2. `400 Bad Request` — Validation Error (`ValidationError`)

**Request:**
```http
POST /auth/register
Content-Type: application/json

{
  "email": "not-an-email",
  "password": "123"
}
```

**Response (`400 Bad Request`, `X-Request-ID: 8f14e45f-eaab-4c1b-9a21-6c7f3b9210aa`):**
```json
{
  "code": "VALIDATION_ERROR",
  "message": "Request validation failed.",
  "details": {
    "email": ["Enter a valid email address."],
    "password": ["Ensure this field has at least 8 characters."]
  },
  "request_id": "8f14e45f-eaab-4c1b-9a21-6c7f3b9210aa"
}
```

---

## 3. `401 Unauthorized` — Invalid or Missing Credentials

**Request:**
```http
POST /v1/emails
Authorization: Bearer lk_live_invalidtoken
```

**Response (`401 Unauthorized`):**
```json
{
  "code": "INVALID_API_KEY",
  "message": "Invalid API key.",
  "details": {},
  "request_id": "2c8d1f70-44a2-4d91-9b21-1234567890ab"
}
```

---

## 4. `403 Forbidden` — Role, Disabled Workspace, or Domain Error

**Request (`DomainError` or DRF `PermissionDenied`):**
```http
POST /v1/emails
Authorization: Bearer lk_live_a1b2c3d4...
```

**Response (`403 Forbidden`):**
```json
{
  "code": "WORKSPACE_NOT_ACTIVE",
  "message": "Workspace must be ACTIVE to send live emails.",
  "details": {
    "workspace_status": "SANDBOX"
  },
  "request_id": "7d4e21a9-1f3b-4c21-98a2-3b4c5d6e7f80"
}
```

---

## 5. `404 Not Found` — Cross-Tenant Isolation or Missing Resource

**Request (Admin of Workspace A targets a key owned by Workspace B):**
```http
DELETE /workspaces/11111111-1111-1111-1111-111111111111/api-keys/99999999-9999-9999-9999-999999999999
```

**Response (`404 Not Found` — prevents leaking whether the ID exists in another workspace):**
```json
{
  "code": "NOT_FOUND",
  "message": "API key not found.",
  "details": {},
  "request_id": "3c2a9d10-7b1e-4e92-a210-91a8b7c6d5e4"
}
```

---

## 6. `429 Too Many Requests` — Rate Limit Exceeded (`Throttled`)

**Response (`429 Too Many Requests`, includes DRF `Retry-After: 13` header):**
```json
{
  "code": "RATE_LIMIT_EXCEEDED",
  "message": "Request was throttled. Expected available in 13 seconds.",
  "details": {
    "retry_after_seconds": 13
  },
  "request_id": "4e12b8a0-9c3d-4f10-8122-001122334455"
}
```

---

## 7. `500 Internal Server Error` — Unhandled Exception (Including `DEBUG=True`)

**Response (`500 Internal Server Error` — stack trace is logged server-side with `request_id`, never returned to the client):**
```json
{
  "code": "INTERNAL_ERROR",
  "message": "An unexpected error occurred.",
  "details": {},
  "request_id": "9f8e7d6c-5b4a-4321-8765-fedcba987654"
}
```
