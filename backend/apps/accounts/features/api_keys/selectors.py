from __future__ import annotations

import uuid

from django.db.models import QuerySet

from apps.accounts.models import ApiKey


def list_workspace_api_keys(*, workspace_id: uuid.UUID) -> QuerySet[ApiKey]:
    """Return every API key in `workspace_id` (active and revoked), newest first."""
    return (
        ApiKey.objects.for_workspace(workspace_id)
        .select_related("created_by", "revoked_by")
        .order_by("-created_at", "-id")
    )
