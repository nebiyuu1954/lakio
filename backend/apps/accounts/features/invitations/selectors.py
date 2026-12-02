from __future__ import annotations

import uuid

from django.db.models import QuerySet

from apps.accounts.models import WorkspaceInvitation


def list_workspace_invitations(*, workspace_id: uuid.UUID) -> QuerySet[WorkspaceInvitation]:
    """Return workspace-scoped invitations ordered newest first."""
    return (
        WorkspaceInvitation.objects.for_workspace(workspace_id)
        .select_related("invited_by")
        .order_by("-created_at", "-id")
    )
