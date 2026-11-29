- **Status:** proposed
- **Last reviewed:** 2026-11-27
- **Owner:** unassigned
- **Inspected commit:** `7e18c178209c60b9fe130ba91b544871b91789d8` (branch `next`)

> **Not our design:** Files under `docs/research/plunk/` are point-in-time research snapshots of Plunk at the inspected commit. Do not treat Plunk's patterns as our target architecture; see [`docs/architecture/decisions/`](../../architecture/decisions/README.md) for what we decided.

# Plunk Research Index

This folder captures verified, read-only findings from inspecting the reference Plunk repository at commit `7e18c178209c60b9fe130ba91b544871b91789d8` on branch `next` (clean working tree).

## Research Snapshot Files

- [Repository Overview](repository-overview.md) — Monorepo applications (`apps/*`), shared packages (`packages/*`), and API/worker code sharing.
- [System Overview](system-overview.md) — Runtime topology, PostgreSQL/Redis stores, external services, and topology diagram.
- [Frontend Architecture](frontend-architecture.md) — Next.js Pages Router, SWR hooks, `ActiveProjectProvider`, `X-Project-Id`, and guards.
- [Backend Architecture](backend-architecture.md) — `apps/api` Express/OvernightJS controllers, middleware, services, queues, and request lifecycles.
- [Infrastructure](infrastructure.md) — Docker Compose, Nginx, PM2 all-in-one container, PostgreSQL, Redis, BullMQ, SES/SNS, S3/MinIO, Stripe.
- [Workflows Index](workflows/README.md) — Deep-traced Plunk workflows (completed and pending).

## How to Reproduce

All git metadata in these snapshots was verified against the local clone with:

```powershell
git -C "C:\Users\Nebiyu\Desktop\Project EmailGo\plunk" rev-parse --abbrev-ref HEAD
git -C "C:\Users\Nebiyu\Desktop\Project EmailGo\plunk" rev-parse HEAD
git -C "C:\Users\Nebiyu\Desktop\Project EmailGo\plunk" status --short
```
