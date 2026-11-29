- **Status:** snapshot
- **Last reviewed:** 2026-11-27
- **Owner:** unassigned
- **Inspected commit:** `7e18c178209c60b9fe130ba91b544871b91789d8` (branch `next`)

> **Not our design:** This is a snapshot of Plunk at the inspected commit. It is not our design. Do not treat it as such.

# Plunk Repository Overview

Plunk is organized as a **Yarn 4.9.1 / Turborepo TypeScript monorepo** (`package.json:1-54`, `turbo.json:1-223`) targeting Node `>=24.22.1` with workspaces declared under `apps/*` and `packages/*`.

## Applications (`apps/*`)

| App | Responsibility | Evidence |
| :--- | :--- | :--- |
| `apps/api` | Express + OvernightJS HTTP API server **and** BullMQ background worker processes sharing the same TypeScript codebase (`src/app.ts` vs. `src/jobs/worker.ts`) | `apps/api/src/app.ts:1-624`, `apps/api/src/jobs/worker.ts:1-182` |
| `apps/web` | Next.js Pages Router dashboard SPA acting as a client-only UI over `apps/api` | `apps/web/package.json:1-79`, `apps/web/src/pages/_app.tsx:1-195` |
| `apps/landing` | Public marketing/landing site Next.js app (port `4000`) | `apps/landing/package.json:1-55`, `docker-entrypoint-nginx.sh` |
| `apps/wiki` | Documentation Next.js site (port `1000`) | `apps/wiki/package.json:1-41`, `docker/nginx/nginx.conf.template:1-165` |
| `apps/smtp` | Standalone SMTP relay daemon (`smtp-server`, `mailparser`) reading Postgres directly on `AUTH`/`MAIL FROM` and forwarding `DATA` to `POST /v1/send` | `apps/smtp/src/server.ts:1-716` |
| `apps/mcp` | Model Context Protocol server (`PlunkClient`) calling Plunk REST endpoints with `Bearer` secret key (excluded from self-host `Dockerfile`) | `apps/mcp/src/index.ts:1-56`, `apps/mcp/src/client.ts:1-165`, `Dockerfile:1-371` |

## Shared Packages (`packages/*`)

| Package | Responsibility | Evidence |
| :--- | :--- | :--- |
| `packages/db` (`@plunk/db`) | Prisma schema (`schema.prisma`), migrations, and exported `@prisma/client` imported by `apps/api`, `apps/smtp`, and frontend types | `packages/db/prisma/schema.prisma:1-954`, `packages/db/src/index.ts:1` |
| `packages/shared` (`@plunk/shared`) | Shared Zod validation schemas, Liquid template helpers, unsubscribe/delivery constants | `packages/shared/src/index.ts:1-9`, `packages/shared/src/schemas/index.ts:1-767` |
| `packages/types` (`@plunk/types`) | Shared TypeScript DTOs, pagination envelopes, job payloads, workflow/segment types | `packages/types/src/index.ts:1-31` |
| `packages/email` (`@plunk/email`) | Platform transactional React email templates and `sendPlatformEmail()` sender helper | `packages/email/src/lib/send.ts:1-29`, `apps/api/src/controllers/Auth.ts:3` |
| `packages/ui` (`@plunk/ui`) | Shared React UI primitives consumed by `apps/web` and `apps/landing` | `packages/ui/src/index.ts:1-3`, `packages/ui/package.json:1-68` |

## Shared API & Worker Process Split

In development and production (`Dockerfile`, `docker-entrypoint-nginx.sh`, `turbo.json`), `apps/api` builds two entry points from one directory:

1. `apps/api/src/app.ts` boots Express, registers 19 top-level OvernightJS controllers + sub-controllers, connects Prisma, and registers 9 repeatable BullMQ cron schedules (`app.ts:482-624`).
2. `apps/api/src/jobs/worker.ts` boots **19 BullMQ `Worker` consumers** (`worker.ts:35-137`) sharing the exact same Prisma client, Redis instance, and `apps/api/src/services/` classes (`EmailService`, `CampaignService`, `WorkflowExecutionService`, etc.).

## How to Reproduce

Inspected directly in `C:\Users\Nebiyu\Desktop\Project EmailGo\plunk`:

```powershell
git -C "C:\Users\Nebiyu\Desktop\Project EmailGo\plunk" rev-parse --abbrev-ref HEAD
git -C "C:\Users\Nebiyu\Desktop\Project EmailGo\plunk" rev-parse HEAD
Get-Content "C:\Users\Nebiyu\Desktop\Project EmailGo\plunk\package.json"
```
