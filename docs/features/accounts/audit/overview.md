- **Status:** accepted
- **Last reviewed:** 2026-12-02
- **Owner:** unassigned

# Immutable Audit Trail (`accounts/features/audit/`)

Implements workspace-scoped compliance/security event recording ([services.py](../../../../backend/apps/accounts/features/audit/services.py)) and paginated read-only querying ([views.py](../../../../backend/apps/accounts/features/audit/views.py)).

## What This Feature Does

1. **Atomic Recording Helper (`record_audit_event`):**
   - Called inside the same `transaction.atomic()` block as workspace, membership, invitation, and future API key mutations so committed mutations never lack audit logs and rolled-back mutations never emit phantom logs.
   - Sanitizes `metadata` defensively to strip forbidden secret keys (`password`, `token`, `secret`, `raw_token`, `raw_key`, `token_hash`, `key_hash`).
2. **Paginated Read Endpoint (`GET /api/workspaces/{workspace_id}/audit-events`):**
   - Restricted to `OWNER` and `ADMIN` (`403` for `DEVELOPER`/`ACCOUNTANT`/`VIEWER`; `404` for non-members).
   - Uses `StandardPageNumberPagination` (`page_size = 25`, `max_page_size = 100`) and supports optional `?action=` and `?target_type=` filters.
   - `AuditEvent.workspace` (`on_delete=PROTECT`) and `AuditEvent.actor` (`on_delete=SET_NULL`) keep audit trails intact even after user account deletion.

## Decisions & Rejected Alternatives

| Decision | Why We Chose It | Rejected Alternative |
| :--- | :--- | :--- |
| **`PageNumberPagination` (`25` default, `100` max)** | Gives dashboard audit tables exact total counts and jump-to-page controls cleanly. | **Unbounded JSON array** (memory bloat as events grow). |
| **Same-transaction writes (`transaction.atomic()`)** | Guarantees strong consistency between security state changes and audit log persistence. | **Fire-and-forget async logging** (loses audit events on worker drops). |
