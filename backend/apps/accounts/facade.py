"""Public Python facade exposed by `accounts` to sibling apps (`mail`, `billing`)."""

from __future__ import annotations

import uuid
from dataclasses import dataclass

from apps.accounts.models import WorkspaceMembership


@dataclass(frozen=True)
class WorkspaceContextDTO:
    """Immutable tenant & role context resolved from PostgreSQL for a request."""

    workspace_id: uuid.UUID
    workspace_name: str
    status: str
    suspended_reason: str | None
    is_disabled: bool
    is_writable: bool
    role: str | None


def get_workspace_context(
    *,
    user_id: uuid.UUID,
    workspace_id: uuid.UUID,
) -> WorkspaceContextDTO | None:
    """Look up a user's live workspace context and role directly from PostgreSQL."""
    membership = (
        WorkspaceMembership.objects.for_workspace(workspace_id)
        .select_related("workspace")
        .filter(user_id=user_id)
        .first()
    )
    if membership is None:
        return None

    workspace = membership.workspace
    return WorkspaceContextDTO(
        workspace_id=workspace.id,
        workspace_name=workspace.name,
        status=workspace.status,
        suspended_reason=workspace.suspended_reason,
        is_disabled=workspace.is_disabled,
        is_writable=workspace.is_writable,
        role=membership.role,
    )
