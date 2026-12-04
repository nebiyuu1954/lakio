- **Status:** planned
- **Last reviewed:** 2026-12-04
- **Owner:** Nebiyu
- **Implementation:** design

> **Placeholder (`[PLACEHOLDER]`):** Detailed `billing` schemas, endpoints, and payment state machines are deferred until P0 — Money design begins.

# Billing, Prepaid Wallets & Ethiopian Payment Rails (`billing`)

## Planned Scope

- **Prepaid ETB `Wallet` & immutable ledger:** Workspace balance tracked in PostgreSQL with `WalletLedger` / `UsageLedger` entries and atomic row locking.
- **v1 Manual Transfer Top-Ups (CBE & Telebirr):** Workspace `Accountant` or `Admin` transfers ETB via CBE or Telebirr, uploads the transfer receipt screenshot (stored in S3/MinIO), and platform staff verifies and approves the top-up in Django Admin to credit the workspace wallet.
- **Future Automated Payment Rails:** Chapa (and direct Telebirr API later) webhook-driven top-ups plugging into the exact same `TopUp` -> `Wallet` credit state machine once business licensing/VAT onboarding is complete.
- **Ethiopian VAT & Invoice Fields:** Capture customer TIN, VAT registration metadata, and sequential invoice records compliant with local accounting workflows.
- **Quota Reserve / Commit / Release (`Rule 6`):** `billing/facade.py` exposes `reserve_quota()`, `commit_usage()`, and `release_quota()` so queued messages reserve credits up front, commit on SES acceptance, and release cleanly on failure or cancellation.

## Open Questions

1. **Receipt upload validation & S3 key scoping:** What file types/size limits apply to CBE/Telebirr receipt screenshots, and how are private S3/MinIO objects served safely to Django Admin reviewers? *(Rationale: Publicly readable receipt buckets would leak customer financial transfers.)*
2. **Idempotent top-up approval & replay defense:** How will manual Admin approvals (and future Chapa webhook handlers) enforce single-credit idempotency using a unique bank/transaction reference? *(Rationale: Double-clicking "Approve" or replaying a webhook must never credit an ETB wallet twice.)*
3. **Reserve-commit-release schema boundary:** Should `QuotaReservation` hold per-message reservations or batch reservations for campaigns, and how does a Celery Beat sweep reconcile stale un-committed reservations after worker crashes? *(Rationale: Leaked reservations silently lock a customer's prepaid ETB balance.)*
4. **VAT & pricing configuration:** Which tax rate, ETB tier pricing, and currency rounding rules live in database/config vs. invoice snapshots at purchase time? *(Rationale: Historical invoices must remain immutable even when prices or tax rules change.)*
5. **Zero-balance behavior for transactional vs. marketing sends:** Should a zero wallet balance block new API/campaign sends immediately at enqueue (`402`/`403`) while letting already-SES-accepted messages finish event tracking? *(Rationale: Hard-stopping mid-pipeline or dropping SNS delivery events corrupts delivery logs.)*

This document will be promoted to `draft` when: P0 — Money (`billing` schema, manual CBE/Telebirr top-up flow, and quota facade) enters design.
