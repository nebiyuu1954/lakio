- **Status:** accepted
- **Last reviewed:** 2026-12-04
- **Owner:** Nebiyu

# Security Guidelines & Review Checklist (`lakio`)

Distilled from `security-audit-skill` and verified lessons from [`docs/research/plunk/`](../research/plunk/README.md), tailored to **Lakio**'s Django 5.x, DRF, PostgreSQL, Redis, Celery, MinIO, AWS SES/SNS, and SMTP architecture.

Use this document **during every vertical feat** (design, implementation, and self-review) and as the baseline checklist before closing **v1 (`P0`)**.

---

## 1. Core Security Review Method

When evaluating or implementing any trust-sensitive path, trace the concrete boundary end-to-end:

1. **Lower-trust principal & input:** Who supplies the request, header, token, webhook, file, or queue payload?
2. **Intended control:** Which check enforces identity, role, workspace scope, state transition, or quota?
3. **Trace to sink:** Follow normalization, caching, serializers, services, Celery tasks, and DB/S3/HTTP sinks—including **sibling, batch, retry, cancellation, error, and admin paths**.
4. **Verify failure modes:** Check absent, empty, zero, negative, maximum, duplicate, expired, revoked, concurrent, and out-of-order inputs.
5. **Smallest effective fix + test:** Enforce the invariant at the last trusted decision point and write a regression test (using dummy tenants/fixtures—never hit live AWS SES, Chapa, or external hosts).

> **Severity vs. hardening:** A missing control is only a vulnerability when a lower-trust principal can cross a boundary for real impact (account takeover, cross-tenant read/write, quota/billing bypass, SSRF, or shared availability loss). Do not guess unobserved proxy/cloud config—flag unknown deployment facts as needing deployment verification.

---

## 2. Domain Checklists

### A. Authentication, Sessions, CSRF & API Keys (`accounts`, `/v1/*`)

- **Strict two-plane isolation:**
  - Dashboard routes use server-side Django sessions (`HttpOnly`, `SameSite=Lax`, `Secure` in prod) + CSRF protection.
  - Public `/v1/*` routes use `ApiKeyAuthentication` (`Authorization: Bearer lk_live_...` / `lk_test_...`) with `SessionAuthentication` disabled so cookie CSRF and bearer auth never mix.
- **Anonymous unsafe auth endpoints:** Because DRF `APIView` bypasses Django's `CsrfViewMiddleware` for unauthenticated requests, wrap `POST /auth/login`, `POST /auth/register`, `POST /auth/password-reset/confirm`, etc. with `@method_decorator(csrf_protect, name="dispatch")` paired with `GET /auth/csrf` (`@ensure_csrf_cookie`).
- **Session lifecycle & invalidation:**
  - Rotate session on login; destroy server-side session immediately on logout (avoid Plunk's non-revocable 7-day JWT gap).
  - On authenticated password change, call `update_session_auth_hash()` and purge other active sessions; on unauthenticated password reset, purge all sessions for the user.
- **API key security (`lk_live_` / `lk_test_`):**
  - Store only `HMAC-SHA256(pepper, raw_key)` with `pepper_version`; authenticate by indexed `key_hash` lookup, never by comparing raw secrets or calling `hmac.compare_digest()` on request input.
  - Never cache raw keys or serialize secrets in list/workspace responses (avoid Plunk's `GET /users/@me/projects` `project.secret` leak to non-admin members).
  - Check `revoked_at IS NULL` and `expires_at` on every lookup via `ApiKey.is_active()`—if caching key metadata, invalidate immediately on revoke/rotate/workspace suspend (avoid Plunk's 60s stale Redis key window).
  - Record successful key create/revoke actions and denied management attempts in `AuditEvent` ([ADR-0013](../architecture/decisions/0013-api-key-lifecycle-scope-and-expiry.md)). Never store raw keys, `key_hash`, or bearer tokens in audit metadata. Failed bearer authentication has no workspace context and must go to structured security logs once `/v1/*` ships.
  - Enforce `lk_test_` keys strictly to Sandbox Inbox (never AWS SES, never deduct ETB wallet); enforce `workspace.status == ACTIVE` before live SES dispatch.
- **Recovery, invites & auth throttling:**
  - Normalize email to trimmed lowercase on write and lookup (`UserManager.normalize_email`).
  - Bind invitation/reset tokens to `HMAC-SHA256` hash, expiry, single-use state, and verified email ownership; keep auth error responses non-enumerating and rate-limited (`ScopedRateThrottle`).

### B. Multi-Tenancy, RBAC & Data Lifecycle (`WorkspaceScopedMixin`, `accounts`, `mail`, `billing`)

- **Mandatory `.for_workspace(workspace)`:** Every tenant-owned model in `accounts`, `mail`, and `billing` must inherit `WorkspaceScopedMixin` / `WorkspaceScopedModel` and query via `.for_workspace()` in selectors/services—never bare `.objects.get(pk=...)` or `PrimaryKeyRelatedField(queryset=Model.objects.all())`.
- **Every nested ID in request bodies:** Validate every foreign ID (`domain_id`, `template_id`, `webhook_id`, etc.) on `create`, `update`, `bulk`, and `duplicate` against the resolved `workspace`, returning `404` on cross-tenant IDs.
- **Internal helper boundaries:** Private service methods and Celery tasks must accept/verify `workspace_id` rather than trusting caller-supplied primary keys alone (avoid Plunk's `EmailService.sendTransactionalEmail` unscoped lookup).
- **Exact role enforcement (not just membership):** Check `WorkspaceMembership.role` per action:
  - `Accountant` accesses billing/usage aggregates only—never message bodies, recipients, or API keys.
  - `Viewer` reads delivery/API logs and Sandbox Inbox—never mutates domains, keys, or sends.
  - Only `Owner`/`Admin` issue `full_access` keys or manage members; only `Owner` transfers ownership or archives/deletes the workspace (enforced with partial unique `OWNER` constraint).
- **Object storage & derived copies:**
  - Prefix MinIO/S3 object keys with `workspace_id/`; validate file size, MIME/content type, and non-executable storage for uploaded CBE/Telebirr payment receipts.
  - Bind signed download URLs to tenant, object, and short expiry.
  - Enforce `Workspace.status` (`SANDBOX`, `PENDING_REVIEW`, `ACTIVE`, `SUSPENDED`, `ARCHIVED`) across APIs, SMTP, and background jobs so suspended/removed members or revoked keys cannot execute queued/deferred mutations.
  - Keep `AuditEvent` protected (`on_delete=models.PROTECT`) and free of raw secrets/credentials.

### C. Async Messaging, Webhooks, SNS & SMTP (`mail`, `smtp`, Celery)

- **Inbound AWS SES/SNS webhooks:** Verify SNS cryptographic signature, `SigningCertURL` host/scheme, expected topic/account, and message freshness before parsing body fields.
- **Monotonic `Message` status machine:** Enforce valid transitions (`queued -> sending -> sent -> delivered/bounced/complained`, plus `scheduled`/`cancelled`) atomically in DB; reject stale/reordered callbacks that would regress a terminal state.
- **Durable idempotency:** Claim `(workspace_id, idempotency_key)` atomically in PostgreSQL before side effects; reject or replay identically without double-sending or double-charging.
- **Per-tenant suppression isolation:** Scope bounces/complaints strictly to `(workspace_id, email_hash/address)`; never leak suppression existence across workspaces and protect `COMPLAINT` entries from casual bypass.
- **Outbound webhook SSRF & DNS-rebinding defense:**
  - Allow only `http`/`https` (prefer `https` in prod) on allowed ports.
  - Resolve DNS and reject loopback (`127.0.0.0/8`, `::1`), private (`10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`, `fc00::/7`), link-local/cloud metadata (`169.254.0.0/16`, `fe80::/10`), multicast/unspecified, IPv4-mapped (`::ffff:169.254.169.254`), 6to4 (`2002::/16`), and NAT64 (`64:ff9b::/96`) addresses.
  - Connect to the validated resolved IP (or re-validate inside socket/DNS hook) to prevent DNS rebinding, and disable or re-validate every HTTP redirect target.
- **Celery & SMTP sidecar:**
  - Never log full API keys, passwords, or sensitive OTP bodies in task logs or dead-letter failure views.
  - Enforce TLS (`587` STARTTLS / `465` TLS) and `lk_live_`/`lk_test_` auth on the SMTP relay, applying the same workspace status, suppression, and quota rules as HTTP `/v1/emails`.

### D. Quotas, Billing & Availability (`billing`, `mail`)

- **Atomic ETB quota accounting:** Execute `reserve_quota -> commit_usage -> release_quota` using PostgreSQL transactions (`select_for_update()` / atomic conditional updates) so concurrent `/v1/emails`, `/batch`, or retries cannot double-spend or drive balances negative.
- **Early size & cardinality bounds:** Reject oversized bodies, attachments, recipient lists, and `/batch` payloads (>100 emails) before queuing, DB amplification, or MIME assembly.
- **Pre-auth cost & rate limits:** Gate expensive operations (password hashing, DB joins, SES calls, receipt uploads) behind authentication and Redis throttles; define intentional fail-open vs. fail-closed behavior if Redis is unavailable (avoid accidental HTTP 500 outages or silent bypasses).
- **Retry & poison-message containment:** Use bounded exponential backoff with jitter and max-retry dead-letter handling in Celery so one malformed message or failing webhook URL cannot starve shared worker pools.

### E. Configuration, Secrets & Injection (`config/`, `docker-compose.yml`, `frontend/`)

- **Production hardening (`config/settings/prod.py`):** Require explicit `SECRET_KEY`, `SERVER_PEPPERS`, `ALLOWED_HOSTS`, `DEBUG = False`, `SECURE_PROXY_SSL_HEADER` (only when behind trusted ingress), and strict CORS allowlists (never `*` with credentials).
- **Error hygiene:** Ensure the global DRF exception handler always emits `{code, message, details, request_id}` without stack traces, SQL errors, or secrets.
- **Secret & dependency hygiene:** Keep `.env`, keys, and local uploads in `.gitignore`; pin dependencies in `uv.lock`; never use `eval()`, `exec()`, shell=True subprocesses, or raw SQL string interpolation.
- **Dashboard frontend (`frontend/`):** Rely on framework auto-escaping; sanitize any HTML preview (e.g., Sandbox Inbox / email templates) in a sandboxed `iframe` (`sandbox=""` / strict CSP) or `DOMPurify` rather than raw DOM injection.

---

## 3. V1 Exit Audit Reminder (Before Starting V2)

> [!IMPORTANT]
> **Mandatory V1 -> V2 Gate:** When **v1 (`P0`)** is complete and **before building any v2 (`P1`) features** (`marketing`, contacts, campaigns, Chapa billing), run a full, multi-phase adversarial security audit of the entire `lakio` repository using the full audit workflow in `C:\Users\Nebiyu\Desktop\Project lakio\security-audit-skill\skills\security-audit\SKILL.md` (validating `findings.json` and `coverage-ledger.json` via WSL or Linux Docker `node:24-alpine`, and outputting artifacts outside the repo at `~/security-audit-skill/lakio/run-<N>`). Fix all confirmed high/critical/medium findings before starting v2.
