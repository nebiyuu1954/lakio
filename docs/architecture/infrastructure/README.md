- **Status:** planned
- **Last reviewed:** 2026-12-04
- **Owner:** Nebiyu
- **Implementation:** design

> **Placeholder (`[PLACEHOLDER]`):** Only the initial component direction is set (`PostgreSQL`, `Redis`, `Celery`, `Amazon SES`, `S3/MinIO`, `Sentry`, planned `Chapa/CBE`). Deployment topology, regions, scaling, and failure modes remain open questions.

# Infrastructure & Operations

## Initial Technology Direction (Undecided Topology)

- **Primary Database:** PostgreSQL (single schema, normal foreign keys)
- **Cache & Broker:** Redis (Django sessions/throttles and Celery broker)
- **Workers:** Celery Worker + Celery Beat
- **Mail & Storage:** Amazon SES (outbound + SNS/SQS feedback), S3/MinIO (email attachments/uploads + private bucket/prefix for `billing` CBE/Telebirr receipt screenshots)
- **Health & Readiness:** `GET /health` endpoint checking web process, PostgreSQL, and Redis readiness for container orchestration
- **Payments & Monitoring:** Planned manual CBE/Telebirr receipt approval in v1, automated Chapa later; Sentry error tracking

*(Explicitly rejected from Plunk: single-container PM2 super-container packaging and runtime `sed` patching of compiled frontend assets; see [`../../research/plunk/infrastructure.md`](../../research/plunk/infrastructure.md).)*

## Open Questions

1. **Deployment target & runtime separation:** Will v1 deploy via multi-container Docker Compose on a VPS/VM or managed PaaS/ECS, separating Gunicorn/Uvicorn web processes, Celery workers, Celery Beat, Nginx, Postgres, and Redis cleanly? *(Rationale: Separating processes lets workers scale independently of HTTP servers and avoids Plunk's monolithic container lifecycle.)*
2. **AWS SES region vs. user latency region:** Which AWS SES region minimizes bounce/latency issues while supporting local Addis Ababa / East Africa API response times? *(Rationale: SES availability, sandbox approval, and round-trip TLS overhead directly constrain worker throughput.)*
3. **Redis persistence & isolation strategy:** Should Django sessions/cache and the Celery broker run on separate Redis logical DBs/instances with distinct eviction and AOF policies? *(Rationale: An `allkeys-lru` cache policy on the Celery broker causes silent task loss under memory pressure.)*
4. **Secrets & pepper management:** How will `DJANGO_SECRET_KEY`, `SERVER_PEPPER` (for `ApiKey` HMAC hashing), Chapa keys, and AWS IAM credentials be stored, rotated, and injected safely? *(Rationale: Compromise of `SERVER_PEPPER` enables offline guessing if leaked alongside DB dumps, while uncoordinated rotation invalidates active API keys.)*
5. **Backup, PITR, and failure modes:** What PostgreSQL backup RPO/RTO and SES failover/pause procedures govern outages when Redis, Postgres, or AWS SES becomes degraded? *(Rationale: Unchecked outages during billing or campaign runs risk duplicate sends or inconsistent wallet balances.)*

This document will be promoted to `draft` when: the P0 hosting topology, AWS region, Redis/Postgres persistence configuration, and failure recovery runbooks are defined.
