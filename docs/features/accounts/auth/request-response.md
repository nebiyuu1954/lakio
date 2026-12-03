- **Status:** accepted
- **Last reviewed:** 2026-11-30
- **Owner:** unassigned

# Dashboard Authentication — JSON Request & Response Scenarios

All `POST /api/auth/*` endpoints enforce CSRF (`X-CSRFToken` matching `csrftoken` cookie from `GET /api/auth/csrf`) and return errors in the canonical `{code, message, details, request_id}` envelope.

---

## 1. CSRF Cookie Bootstrap (`GET /api/auth/csrf`)

**Request:**
```http
GET /api/auth/csrf
```

**Response (`200 OK`, sets `csrftoken` cookie with `SameSite=Lax`, `HttpOnly=False`):**
```json
{
  "csrf_token": "r4nD0mCsRfT0k3n..."
}
```

**Missing or Invalid `X-CSRFToken` on Any `POST /api/auth/*` (`403 Forbidden`):**
```json
{
  "code": "CSRF_FAILED",
  "message": "CSRF verification failed.",
  "details": {},
  "request_id": "a1b2c3d4-0000-4000-8000-111122223333"
}
```

---

## 2. Account Registration (`POST /api/auth/register`, `5/hour` per IP)

**Request:**
```http
POST /api/auth/register
Content-Type: application/json
X-CSRFToken: <token>

{
  "email": "  Abebe.K@Fintech.ET ",
  "password": "StrongPassword123!"
}
```

**Response (`201 Created` — no `sessionid` cookie yet; verification link emailed):**
```json
{
  "detail": "Account created. Please check your email to verify your address.",
  "user": {
    "id": "6f7e8d9c-1122-4433-8899-aabbccddeeff",
    "email": "abebe.k@fintech.et",
    "email_verified_at": null,
    "terms_accepted_at": "2026-11-30T19:40:00Z",
    "terms_version": "2026-11",
    "created_at": "2026-11-30T19:40:00Z"
  }
}
```

**Duplicate Email (`400 Bad Request`):**
```json
{
  "code": "VALIDATION_ERROR",
  "message": "Request validation failed.",
  "details": {
    "email": ["A user with this email already exists."]
  },
  "request_id": "b1c2d3e4-1111-4111-8111-222233334444"
}
```

---

## 3. Email Verification (`POST /api/auth/verify-email` & `POST /api/auth/verify-email/resend`)

**Verify Request:**
```json
{
  "token": "eyJ1aWQiOiI2ZjdlOGQ5Yy0xMTIyLTQ0MzMtODg5OS1hYWJiY2NkZGVlZmYi..."
}
```

**Success (`200 OK`):**
```json
{
  "detail": "Email verified successfully.",
  "email_verified_at": "2026-11-30T19:42:00Z"
}
```

**Expired, Tampered, or Replayed Token (`400 Bad Request`):**
```json
{
  "code": "INVALID_VERIFICATION_TOKEN",
  "message": "Verification link is invalid or has expired.",
  "details": {},
  "request_id": "c2d3e4f5-2222-4222-8222-333344445555"
}
```

**Resend Request (`POST /api/auth/verify-email/resend`, `3/hour` per IP & email, always `200 OK`):**
```json
// Request
{
  "email": "abebe.k@fintech.et"
}

// Response (200 OK)
{
  "detail": "If an account exists and is unverified, a verification link has been sent."
}
```

---

## 4. Login (`POST /api/auth/login`, `5/min` per IP + email)

**Request:**
```json
{
  "email": "ABEBE.K@fintech.et",
  "password": "StrongPassword123!"
}
```

**Success (`200 OK`, sets `HttpOnly` `sessionid` cookie and rotates `csrftoken`):**
```json
{
  "id": "6f7e8d9c-1122-4433-8899-aabbccddeeff",
  "email": "abebe.k@fintech.et",
  "email_verified_at": "2026-11-30T19:42:00Z",
  "terms_accepted_at": "2026-11-30T19:40:00Z",
  "terms_version": "2026-11",
  "created_at": "2026-11-30T19:40:00Z"
}
```

**Wrong Password, Unknown Email, or Inactive User (`401 Unauthorized`):**
```json
{
  "code": "INVALID_CREDENTIALS",
  "message": "Invalid email or password.",
  "details": {},
  "request_id": "d3e4f5a6-3333-4333-8333-444455556666"
}
```

**Valid Password Before Verification (`403 Forbidden`):**
```json
{
  "code": "EMAIL_NOT_VERIFIED",
  "message": "Please verify your email address before signing in.",
  "details": {},
  "request_id": "e4f5a6b7-4444-4444-8444-555566667777"
}
```

**Rate Limit Exceeded (`429 Too Many Requests`, includes `Retry-After` header):**
```json
{
  "code": "RATE_LIMIT_EXCEEDED",
  "message": "Request was throttled. Expected available in 59 seconds.",
  "details": {
    "retry_after_seconds": 59
  },
  "request_id": "f5a6b7c8-5555-4555-8555-666677778888"
}
```

---

## 5. Current User (`GET /api/auth/me`) & Logout (`POST /api/auth/logout`)

**`GET /api/auth/me` (Authenticated -> `200 OK` same user object as login; Unauthenticated / After Logout -> `403`):**
```json
{
  "code": "NOT_AUTHENTICATED",
  "message": "Authentication credentials were not provided.",
  "details": {},
  "request_id": "01234567-6666-4666-8666-777788889999"
}
```

**`POST /api/auth/logout` (with `X-CSRFToken`) -> `204 No Content`** (flushes server session immediately).

---

## 6. Password Change (`POST /api/auth/password/change`)

**Request (authenticated + `X-CSRFToken`):**
```json
{
  "current_password": "StrongPassword123!",
  "new_password": "EvenStrongerPassword456!"
}
```

**Response (`200 OK` — keeps current browser session active; invalidates all other sessions):**
```json
{
  "detail": "Password updated successfully."
}
```

**Incorrect `current_password` (`400 Bad Request`):**
```json
{
  "code": "VALIDATION_ERROR",
  "message": "Request validation failed.",
  "details": {
    "current_password": ["Current password is incorrect."]
  },
  "request_id": "12345678-7777-4777-8777-88889999aaaa"
}
```

---

## 7. Password Reset (`POST /api/auth/password-reset` & `POST /api/auth/password-reset/confirm`)

**Request Reset (`3/hour` per IP + email, always `200 OK`):**
```json
// Request
{
  "email": "abebe.k@fintech.et"
}

// Response (200 OK)
{
  "detail": "If an account exists for that email, a password reset link has been sent."
}
```

**Confirm Reset (`POST /api/auth/password-reset/confirm`, `5/hour` per IP, invalidates ALL active sessions):**
```json
// Request
{
  "uid": "NmY3ZThkOWMtMTEyMi00NDMzLTg4OTktYWFiYmNjZGRlZWZm",
  "token": "c8z3w9-4f8b7a...",
  "new_password": "BrandNewPassword789!"
}

// Response (200 OK)
{
  "detail": "Password has been reset successfully."
}
```

**Invalid or Replayed Reset Token (`400 Bad Request`):**
```json
{
  "code": "INVALID_RESET_TOKEN",
  "message": "Password reset link is invalid or has expired.",
  "details": {},
  "request_id": "23456789-8888-4888-8888-9999aaaabbbb"
}
```

---

## 8. Delete Account (`DELETE /api/auth/me`)

**Request (authenticated + `X-CSRFToken`):**
```json
{
  "current_password": "StrongPassword123!"
}
```

**Response:** `204 No Content` (when the caller does not own any non-`ARCHIVED` workspace).

**Blocked While Owning Non-`ARCHIVED` Workspaces (`409 Conflict`):**
```json
{
  "code": "OWNER_OF_ACTIVE_WORKSPACES",
  "message": "Transfer ownership or archive your active workspaces before deleting your account.",
  "details": {
    "workspace_ids": ["b4c1d2e3-4411-489a-8c22-112233445566"]
  },
  "request_id": "34567890-9999-4999-8999-aaaabbbbcccc"
}
```
