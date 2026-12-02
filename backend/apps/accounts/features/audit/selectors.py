from __future__ import annotations

import uuid

from django.db.models import QuerySet

from apps.accounts.models import AuditEvent


def list_workspace_audit_events(
    *,
    workspace_id: uuid.UUID,
    action: str | None = None,
    target_type: str | None = None,
) -> QuerySet[AuditEvent]:
    """Return workspace-scoped audit events newest first, optionally filtered."""
    queryset = (
        AuditEvent.objects.for_workspace(workspace_id)
        .select_related("actor")
        .order_by("-created_at", "-id")
    )
    if action:
        queryset = queryset.filter(action=action)
    if target_type:
        queryset = queryset.filter(target_type=target_type)
    return queryset
