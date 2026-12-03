- **Status:** accepted
- **Last reviewed:** 2026-12-02
- **Owner:** unassigned

# Lakio Target System Overview

**Lakio** (*"Email delivery, made simple."*) is a **Django 5.x + Django REST Framework (DRF) modular monolith** backed by a single PostgreSQL schema, Redis + Celery background workers, Amazon SES, S3/MinIO, and local Ethiopian payment rails (v1 manual CBE/Telebirr receipt approval, Chapa later).

> **Design phase note:** We are currently completing foundation design before Feat 1 implementation. No Django application code has been written yet. Pipelines not yet deep-dived (email delivery, workers, SMTP, frontend, deployment topology) are tracked as [`planned`](backend/email-delivery.md) placeholders.

## Context Map

- **Dashboard client (browser):** Authenticates human users via same-site Django `HttpOnly` session cookies + explicit CSRF enforcement (`ADR-0002`, `ADR-0012`) and communicates exclusively with `/api/*` dashboard endpoints under `/api/workspaces/<uuid>/...` via React + Vite + TanStack Router (`frontend/README.md` — see [`frontend/README.md`](frontend/README.md)).
- **Developer / Integration clients:** Authenticate via scoped hashed API keys (`Authorization: Bearer lk_live_...` or `lk_test_...`) targeting public `/v1/*` endpoints.
- **Modular Monolith (`accounts`, `mail`, `billing`):** Three cohesive P0 Django apps sharing one PostgreSQL database with normal foreign keys and enforced cross-app `<app>/facade.py` boundaries ([ADR-0001](decisions/0001-modular-monolith.md), [ADR-0009](decisions/0009-p0-delivery-core-scope.md), [`backend/application-structure.md`](backend/application-structure.md)).
- **Celery Workers + Redis:** Execute asynchronous email sends, feedback processing, sweeps, and billing commits out-of-band from HTTP request handlers ([ADR-0006](decisions/0006-background-jobs.md), [`backend/workers/README.md`](backend/workers/README.md)).
- **SMTP Sidecar (planned):** Separate SMTP submission service delegating auth and message submission via API keys ([`backend/smtp/README.md`](backend/smtp/README.md)).
- **External Integrations:** Amazon SES (outbound SMTP/API), Amazon SNS/SQS (delivery/bounce/complaint/inbound webhooks), S3/MinIO (attachments/uploads + billing receipt screenshots), Sentry (errors), and v1 manual CBE/Telebirr receipt approval (Chapa automated billing later).

## Request Lifecycle & Trust Boundaries

1. **Dashboard plane:** Browser session cookie (`HttpOnly`, `SameSite=Lax`) resolves authenticated `User` via DRF `SessionAuthentication` (enforcing CSRF on authenticated unsafe requests), while anonymous unsafe auth endpoints (`/auth/login`, `/auth/register`, `/auth/password-reset/confirm`) explicitly apply `@csrf_protect` paired with `GET /auth/csrf` (`@ensure_csrf_cookie`) per [`backend/authentication.md`](backend/authentication.md). URL `workspace_id` + DRF permission classes verify `WorkspaceMembership` role and `!workspace.is_disabled` (`workspace.status != SUSPENDED`).
2. **Public API plane:** `Authorization: Bearer lk_live_...` (or `lk_test_...` for Sandbox Inbox) resolves `ApiKey` via fast HMAC-SHA256 hash lookup (`key_hash`), derives the single owning `Workspace`, checks key expiry/revocation, environment, and scope, applies DRF throttling, and never allows dashboard-only workspace administration. Live external SES sending requires `workspace.status == ACTIVE`.
3. **Async worker boundary:** DB transactions commit state *before* `transaction.on_commit()` dispatches Celery tasks carrying `(workspace_id, object_id)`. Tasks always re-verify tenant state from PostgreSQL rather than trusting Redis caches.
4. **Webhook boundary:** External provider callbacks (SES/SNS, Chapa) enter unauthenticated endpoints guarded strictly by cryptographic signature verification and replay protections before updating `mail` or `billing` state.

## Pending Architecture Areas (Placeholders)

- Email delivery pipeline, status machine & SNS suppression: [`backend/email-delivery.md`](backend/email-delivery.md)
- Background queue topology & Celery sweeps: [`backend/workers/README.md`](backend/workers/README.md)
- SMTP relay architecture: [`backend/smtp/README.md`](backend/smtp/README.md)
- Frontend architecture & conventions: [`frontend/README.md`](frontend/README.md) ([ADR-0012](decisions/0012-frontend-stack-and-structure.md))
- Infrastructure & deployment topology: [`infrastructure/README.md`](infrastructure/README.md)
