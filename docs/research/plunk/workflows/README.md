- **Status:** proposed
- **Last reviewed:** 2026-11-27
- **Owner:** unassigned
- **Inspected commit:** `7e18c178209c60b9fe130ba91b544871b91789d8` (branch `next`)

> **Not our design:** Workflow documents in this directory capture verified Plunk source code at commit `7e18c178209c60b9fe130ba91b544871b91789d8` (`next`). They are reference snapshots, not our architecture.

# Plunk Workflow Snapshots Index

## Completed Investigations

- [Authentication Workflows](authentication.md) — Dashboard user login/signup/OAuth/reset/Turnstile flows, stateless JWT cookie handling, and developer API key authentication.
- [Authorization and Tenancy Workflows](authorization-and-tenancy.md) — `Membership` RBAC, `X-Project-Id` tenant scoping, per-resource and worker scoping evidence, and Redis auth caching.

## Pending Investigations

- **Email Sending Pipeline (Task 4):** Full end-to-end transactional, campaign, and scheduled email processing, MIME construction, SES send path, throttling, and failure retries.
- **SNS Feedback & Suppression Processing (Task 4/5):** Exact bounce/complaint rate calculations, suppression recording, auto-disable enforcement thresholds, and inbound email parsing.
- **Workflow Automation Engine & Campaign Batching:** Full line-by-line verification of `WorkflowExecutionService.ts` (`lines 201-1535`), `SegmentService.ts` (`lines 421-1435`), and `CampaignService.ts` (`lines 751-1600`).

## How to Reproduce

Workflows are traced directly from `apps/api/src/controllers/`, `apps/api/src/middleware/`, `apps/api/src/services/`, `apps/api/src/jobs/`, `apps/web/src/`, and `packages/db/prisma/schema.prisma` on commit `7e18c178209c60b9fe130ba91b544871b91789d8`.
