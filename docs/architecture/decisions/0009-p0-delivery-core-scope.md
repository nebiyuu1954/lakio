- **Status:** accepted
- **Last reviewed:** 2026-11-28
- **Owner:** unassigned

# ADR-0009: Scope `mail` to P0 Delivery Core (Defer `marketing` & `workflows` Apps to P1/P2)

- **Status:** Accepted (updates [ADR-0001](0001-modular-monolith.md))
- **Date:** 2026-11-28

## Context

[ADR-0001](0001-modular-monolith.md) originally listed templates, contacts, segments, campaigns, and workflows inside the `mail` app alongside transactional sending, domains, and suppressions. Reviewing the Plunk codebase (`~10,000+` lines across campaigns, segments, contacts, and workflow execution) confirmed that bundling P1/P2 marketing and automation features directly inside `mail` would bloat the critical delivery path and complicate any future service extraction.

## Decision

Keep **three Django apps for P0** (`accounts`, `mail`, `billing`), while narrowing `mail` strictly to the **P0 Delivery Core**:

- **`mail` (P0 Delivery Core):** Sending domains, `Message`, `EmailEvent`, per-tenant suppressions, `IdempotencyKey`, outbound webhooks, `ApiRequest` logs, and AWS SES/SNS delivery.
- **Future P1/P2 apps (`marketing`, `workflows`):** Added as separate sibling Django apps inside the same modular monolith only when P1/P2 begins, invoking `mail/facade.py` (`send_email()`, `is_suppressed()`) rather than living inside `mail`.

## Consequences

- **Positive:** Prevents premature empty-app boilerplate during P0 while keeping `mail` small, testable, and cleanly extractable if send volume exceeds 5–10M emails/month.
- **Negative:** Requires adding a `marketing` (and later `workflows`) app entry and `import-linter` contract when P1 starts.

## Alternatives Considered

- **Bundling all marketing & workflow models into `mail` permanently:** Rejected to keep the delivery hot path isolated from campaign/workflow complexity.
- **Scaffolding empty `marketing` and `workflows` apps in P0:** Rejected to avoid empty boilerplate before P1 begins.

## Links to Affected Docs

- [ADR-0001](0001-modular-monolith.md)
- [`../backend/application-structure.md`](../backend/application-structure.md)
- [`../../../PLAN.md`](../../../PLAN.md)
