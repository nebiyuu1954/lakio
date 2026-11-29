- **Status:** snapshot
- **Last reviewed:** 2026-11-27
- **Owner:** unassigned
- **Inspected commit:** `7e18c178209c60b9fe130ba91b544871b91789d8` (branch `next`)

> **Not our design:** This is a snapshot of Plunk at the inspected commit. It is not our design. Do not treat it as such.

# Plunk System Overview

At commit `7e18c178209c60b9fe130ba91b544871b91789d8`, Plunk runs as a reverse-proxied set of Node.js services backed by PostgreSQL, Redis, S3/MinIO, and AWS SES/SNS.

## Runtime Processes

- **HTTP API (`apps/api/src/app.ts`):** Express + OvernightJS serving dashboard endpoints (`next_token` cookie + `X-Project-Id`), public API `/v1/*` (`Bearer pk_*`/`sk_*`), and incoming webhooks (`/webhooks/sns`, `/webhooks/incoming/stripe`) on port `8080`.
- **Queue Worker (`apps/api/src/jobs/worker.ts`):** Standalone Node process running 19 BullMQ workers (SES email dispatch, campaigns, workflows, imports, DNS checks, cleanups, metering, and sweeps).
- **Dashboard (`apps/web`) & Secondary Web Apps (`apps/landing`, `apps/wiki`):** Next.js frontends running on ports `3000`, `4000`, and `1000` (`docker/nginx/nginx.conf.template`).
- **SMTP Relay (`apps/smtp/src/server.ts`):** Listens on `465`/`587`, validates auth/domains against PostgreSQL via Prisma (`server.ts:272-352`), parses MIME via `simpleParser`, and calls `POST ${API_URI}/v1/send` (`server.ts:373-560`).
- **MCP Server (`apps/mcp/src/`):** Standalone client-facing MCP server (`index.ts`, `client.ts`) authenticating to `apps/api` with `Bearer sk_*`.

## Data Stores & External Services

- **PostgreSQL (`packages/db/prisma/schema.prisma`):** Stores 19 Prisma models across users, projects, memberships, domains, contacts, templates, segments, campaigns, workflows, emails, events, idempotency keys, throttle claims, and API request logs.
- **Redis (`apps/api/src/database/redis.ts`):** Stores BullMQ queues, auth/analytics/security caches (`Keys`), and token-bucket rate limits.
- **AWS SES & SNS (`SESService.ts`, `Webhooks.ts:169-764`):** SES delivers raw MIME emails (`sendRawEmail`); SNS delivers Delivery/Open/Click/Bounce/Complaint/Inbound events back to `POST /webhooks/sns`.
- **S3 / MinIO (`S3Service.ts`, `Uploads.ts`):** Stores uploaded images/files when `S3_ENABLED` is configured.
- **Other optional external services:** Stripe billing (`stripe.ts`, `Webhooks.ts:770-1030`), Cloudflare Turnstile (`TurnstileService.ts`), Google/GitHub OAuth (`Oauth/`), OpenRouter phishing scan (`SecurityService.ts:1050-1176`), and `ntfy` alerts (`NtfyService.ts`).

## Runtime Topology

```mermaid
flowchart TB
    Browser["User Browser"] --> Nginx["Nginx Reverse Proxy"]
    Dev["Developer App (REST)"] --> API["apps/api Server :8080"]
    SMTPClient["SMTP Client"] --> SMTP["apps/smtp :465 / :587"]
    AIClient["AI Client"] --> MCP["apps/mcp (External)"]

    Nginx --> Web["apps/web :3000"]
    Nginx --> Landing["apps/landing :4000"]
    Nginx --> Wiki["apps/wiki :1000"]
    Nginx --> API

    Web -->|"JSON + Cookie(next_token) + X-Project-Id"| API
    SMTP -->|"POST /v1/send (Bearer sk_*)"| API
    MCP -->|"REST API (Bearer sk_*)"| API

    API --> PG[("PostgreSQL (Prisma)")]
    API --> Redis[("Redis (Cache + BullMQ)")]
    API --> S3[("S3 / MinIO")]
    SMTP -->|"AUTH & Domain lookup"| PG

    Worker["apps/api Worker (19 BullMQ Workers)"] --> PG
    Worker --> Redis
    Worker --> S3
    Worker -->|"sendRawEmail"| SES["AWS SES"]
    SES --> SNS["AWS SNS"]
    SNS -->|"POST /webhooks/sns"| API

    API --> AuthExt["Google/GitHub OAuth + Turnstile + Stripe"]
    Worker --> ExtWorker["OpenRouter + Stripe Metering + DNS"]
    API --> Ntfy["ntfy"]
    Worker --> Ntfy
```

## How to Reproduce

Topology derived from reading `apps/api/src/app.ts`, `apps/api/src/jobs/worker.ts`, `apps/smtp/src/server.ts`, `apps/mcp/src/client.ts`, `docker-compose.yml`, and `docker/nginx/nginx.conf.template` on commit `7e18c178209c60b9fe130ba91b544871b91789d8`.
