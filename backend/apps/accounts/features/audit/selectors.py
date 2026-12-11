from __future__ import annotations

import uuid

from django.db.models import Q, QuerySet

from apps.accounts.models import AuditEvent

_OWNERSHIP_TRANSFER = "workspace.ownership_transferred"

# Readable groups for the dashboard filter. Ownership transfer is a team change,
# so it belongs to "team" even though its action starts with "workspace.".
AUDIT_CATEGORIES: dict[str, Q] = {
    "team": Q(action__startswith="member.") | Q(action=_OWNERSHIP_TRANSFER),
    "api_keys": Q(action__startswith="api_key."),
    "invitations": Q(action__startswith="invitation."),
    "domains": Q(action__startswith="domain."),
    "suppressions": Q(action__startswith="suppression."),
    "workspace": Q(action__startswith="workspace.") & ~Q(action=_OWNERSHIP_TRANSFER),
}


def list_workspace_audit_events(
    *,
    workspace_id: uuid.UUID,
    action: str | None = None,
    target_type: str | None = None,
    category: str | None = None,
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
    if category:
        queryset = queryset.filter(AUDIT_CATEGORIES[category])
    return queryset
