- **Status:** snapshot
- **Last reviewed:** 2026-11-27
- **Owner:** unassigned
- **Inspected commit:** `7e18c178209c60b9fe130ba91b544871b91789d8` (branch `next`)

> **Not our design:** This is a snapshot of Plunk at the inspected commit. It is not our design. Do not treat it as such. We **explicitly do not intend to copy** Plunk's all-in-one PM2 super-container or boot-time `sed` bundle patching.

# Plunk Infrastructure & Deployment

## Backing Infrastructure & External Integrations

- **PostgreSQL (`packages/db/prisma/schema.prisma`, `docker-compose.yml`):** System of record accessed via Prisma (`DATABASE_URL` and `DIRECT_DATABASE_URL`, `constants.ts:82-83`).
- **Redis & BullMQ (`apps/api/src/database/redis.ts`, `QueueService.ts`, `worker.ts`):** Redis powers both application caches/rate limits and BullMQ queues across 19 workers plus 9 repeatable cron schedules registered in `app.ts:482-624`.
- **AWS SES & SNS (`SESService.ts`, `Webhooks.ts:169-764`):** Worker delivers RFC 5322 MIME mail via `ses.sendRawEmail` with `SES_CONFIGURATION_SET` and `plunk-project` tag (`email-processor.ts`, `SESService.ts:127-283`); SNS delivers feedback and inbound messages (`Received`) to `POST /webhooks/sns`.
- **S3 / MinIO (`S3Service.ts`, `docker/docker-compose.dev.yml`, `docker-compose.yml`):** Optional (`S3_ENABLED`, `constants.ts:35-46`) object storage for dashboard image uploads (`Uploads.ts`) and storage-backed content.
- **Stripe (`app/stripe.ts`, `MeterService.ts`, `Webhooks.ts:770-1030`):** Optional managed SaaS billing (`STRIPE_ENABLED`, `constants.ts:100-106`) with Checkout, metered usage reporting (`meterQueue`), card verification, and webhook-driven suspension (`PAYMENT_FAILED`).

## Container Packaging, Nginx & PM2

- **Local development (`docker/docker-compose.dev.yml:1-52`):** Runs only Postgres (`55432:5432`), Redis (`56379:6379`), and MinIO (`9000`/`9001`), while Node apps run on the host via Turborepo (`turbo.json`).
- **Production / Self-Host (`Dockerfile:1-371`, `docker-compose.yml:1-266`, `docker-entrypoint-nginx.sh:1-224`):**
  - Default `SERVICE=all` boots **Nginx, `api`, `worker`, `smtp`, `web`, `landing`, and `wiki` inside one Alpine container managed by `pm2@5.4.2`** alongside `postgres`, `redis`, `minio`, and `ntfy` Compose services.
  - `docker/nginx/setup-nginx.sh` and `docker/nginx/nginx.conf.template` generate subdomain virtual hosts routing traffic to `127.0.0.1` ports `8080` (`api`), `3000` (`web`), `4000` (`landing`), `1000` (`wiki`), and `8888` (`smtp` ACME challenge).
  - Because Next.js bakes `NEXT_PUBLIC_*` URLs at image build time, `docker/replace-urls-optimized.sh:1-123` rewrites compiled `.next` bundles with `sed` on container startup.

## How to Reproduce

Derived from `Dockerfile`, `docker-compose.yml`, `docker/docker-compose.dev.yml`, `docker-entrypoint-nginx.sh`, `docker/nginx/nginx.conf.template`, `docker/nginx/setup-nginx.sh`, `docker/replace-urls-optimized.sh`, `apps/api/src/app/constants.ts`, `apps/api/src/app/stripe.ts`, and `apps/api/src/controllers/Webhooks.ts`.
