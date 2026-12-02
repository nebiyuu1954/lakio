from __future__ import annotations

import uuid
from dataclasses import dataclass

from django.db.models import Count, Q, QuerySet
from django.utils import timezone

from apps.accounts.models import ApiKey, Workspace, WorkspaceMembership


@dataclass(frozen=True)
class WorkspaceSummary:
    """Projected workspace read model including membership role and active counts."""

    workspace: Workspace
    role: str
    member_count: int
    api_key_count: int


def _active_key_filter() -> Q:
    now = timezone.now()
    return Q(workspace__apikey__revoked_at__isnull=True) & (
        Q(workspace__apikey__expires_at__isnull=True) | Q(workspace__apikey__expires_at__gt=now)
    )


def list_user_workspaces(*, user_id: uuid.UUID) -> list[WorkspaceSummary]:
    """Return all workspaces the user belongs to, newest first."""
    memberships = (
        WorkspaceMembership.objects.filter(user_id=user_id)
        .select_related("workspace")
        .annotate(
            member_count=Count("workspace__workspacemembership", distinct=True),
            api_key_count=Count("workspace__apikey", filter=_active_key_filter(), distinct=True),
        )
        .order_by("-workspace__created_at", "-workspace__id")
    )
    return [
        WorkspaceSummary(
            workspace=m.workspace,
            role=m.role,
            member_count=int(m.member_count),
            api_key_count=int(m.api_key_count),
        )
        for m in memberships
    ]


def get_workspace_summary(
    *,
    workspace_id: uuid.UUID,
    role: str,
) -> WorkspaceSummary:
    """Return single-workspace metadata with live member and active API key counts."""
    now = timezone.now()
    workspace = Workspace.objects.annotate(
        member_count=Count("workspacemembership", distinct=True),
        api_key_count=Count(
            "apikey",
            filter=Q(apikey__revoked_at__isnull=True)
            & (Q(apikey__expires_at__isnull=True) | Q(apikey__expires_at__gt=now)),
            distinct=True,
        ),
    ).get(pk=workspace_id)
    return WorkspaceSummary(
        workspace=workspace,
        role=role,
        member_count=int(workspace.member_count),
        api_key_count=int(workspace.api_key_count),
    )


def list_workspace_members(*, workspace_id: uuid.UUID) -> QuerySet[WorkspaceMembership]:
    """Return all memberships in `workspace_id` ordered cleanly by join time."""
    return (
        WorkspaceMembership.objects.for_workspace(workspace_id)
        .select_related("user")
        .order_by("created_at", "id")
    )


def list_member_created_active_keys(
    *,
    workspace_id: uuid.UUID,
    member_id: uuid.UUID,
) -> QuerySet[ApiKey] | None:
    """Return active keys created by `member_id` inside `workspace_id`, or `None` if absent."""
    membership = (
        WorkspaceMembership.objects.for_workspace(workspace_id)
        .filter(id=member_id)
        .values("user_id")
        .first()
    )
    if membership is None:
        return None

    now = timezone.now()
    return (
        ApiKey.objects.for_workspace(workspace_id)
        .filter(created_by_id=membership["user_id"], revoked_at__isnull=True)
        .filter(Q(expires_at__isnull=True) | Q(expires_at__gt=now))
        .order_by("-created_at", "-id")
    )
