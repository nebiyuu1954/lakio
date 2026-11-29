- **Status:** planned
- **Last reviewed:** 2026-11-28
- **Owner:** unassigned

> **Placeholder (`[PLACEHOLDER]`):** Service-layer patterns will be codified after we build and review the first two vertical slices so conventions reflect real code rather than abstract guesses.

# Services and Domain Logic Conventions

## Planned Contents

- **Selectors vs. Services split:** Clear rules for when read queries belong in `features/<feature>/selectors.py` versus state mutations in `features/<feature>/services.py` (per [`application-structure.md`](application-structure.md)).
- **Database transaction & lock boundaries:** Standard `transaction.atomic()` usage, `select_for_update()` ordering to prevent deadlocks, and `transaction.on_commit()` integration.
- **Error translation:** Mapping domain exceptions cleanly to DRF error codes and `{code, message, details, request_id}`.
- **Domain events & audit trail:** Emitting structured `AuditEvent` records and cross-app facade events without leaking ORM objects across `accounts`, `mail`, and `billing`.

## Open Questions

1. **Service function style:** Should mutations be module-level typed functions (e.g. `services.create_api_key(...)`) or stateless service classes? *(Rationale: Picking one idiomatic Python pattern keeps AI-generated slices and reviews uniform.)*
2. **Domain exception hierarchy:** Should each app define typed domain exception classes caught by a custom DRF exception handler, rather than raising DRF `APIException` inside business logic? *(Rationale: Keeping HTTP framework exceptions out of `services.py` ensures Celery tasks and CLI commands can reuse services cleanly.)*
3. **Audit logging guarantee:** Should `AuditEvent` writes sit inside the same database transaction as the mutation they record, or dispatch asynchronously? *(Rationale: Transactional audit writes prevent silent audit gaps on security events while risking rollback coupling on failures.)*
4. **Facade DTO versioning:** How will frozen dataclass DTOs returned by `<app>/facade.py` handle evolving fields cleanly across `accounts`, `mail`, and `billing`? *(Rationale: Unchecked DTO changes could create friction equivalent to tight coupling.)*
5. **Phase 1 outbox vs. `transaction.on_commit()`:** At what exact consumer count do we graduate from direct `transaction.on_commit(task.delay)` to a persisted transactional outbox table? *(Rationale: Premature outbox tables add operational weight before multiple consumers exist, while late adoption risks missed side effects.)*

This document will be promoted to `draft` when: the first vertical slice (`accounts` workspace/API key management) is implemented and reviewed.
