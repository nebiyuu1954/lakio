- **Status:** draft
- **Last reviewed:** 2026-12-04
- **Owner:** Nebiyu
- **Implementation:** partial

# Services and Domain Logic Conventions

Conventions established during Feat 1A (`core/`) and Feat 1B (`accounts/features/auth/`) governing business logic, transactions, domain exceptions, and cross-app DTOs.

## 1. Service Function Style & Selectors Split

- **Module-level typed functions** live in `apps/<app>/features/<feature>/services.py` (mutations, transactions, password/token operations) and `selectors.py` (workspace-scoped read queries).
- Views and serializers stay thin: serializers validate HTTP payload structure, views handle HTTP-only boundaries (sessions, cookies, `login()`, `logout()`, `update_session_auth_hash()`, HTTP status codes), and services own domain rules.

## 2. Domain Exception Hierarchy (`core/exceptions.py`)

- Services and Celery tasks **never** raise DRF `APIException`s directly. Instead, they raise typed subclasses of `core.exceptions.DomainError` (`code`, `message`, `status_code`, `details`).
- `core.exceptions.custom_exception_handler` translates `DomainError` subclasses cleanly into the canonical `{code, message, details, request_id}` HTTP JSON envelope.

## 3. Transactions, Audit Atomicity & Lock Ordering

- Multi-row mutations and concurrency-sensitive reads (such as `verify_email_token`, `accept_invitation`, or `transfer_workspace_ownership` `select_for_update().order_by("id")`) run inside `with transaction.atomic():`.
- Security and compliance `AuditEvent` writes (`record_audit_event()`) always sit inside the same `transaction.atomic()` block as the workspace, membership, invitation, or API-key mutation so rolled-back mutations never emit phantom audit logs and committed mutations never lack audit trails.
- External I/O (sending emails, enqueueing Celery jobs) runs **after** the `transaction.atomic()` block commits (or inside `transaction.on_commit()` hooks) so rolled-back transactions never trigger side effects.

## 4. Cross-App Facade Boundary (`ADR-0001`)

- Sibling apps (`accounts`, `mail`, `billing`) communicate strictly through `<app>/facade.py` returning `@dataclass(frozen=True)` DTOs or primitive types, verified automatically by `import-linter`.

## Remaining Open Items (To Finalize in Feat 2)

- **Transactional outbox threshold:** Decide in Task 4/6 whether `mail` sending needs a persisted outbox table alongside `transaction.on_commit()`.
