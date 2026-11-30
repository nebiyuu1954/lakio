from __future__ import annotations

import uuid
from typing import Any, TypeVar

from django.db import models

_ModelT = TypeVar("_ModelT", bound=models.Model)


class WorkspaceQuerySet(models.QuerySet[_ModelT]):
    """QuerySet enforcing explicit workspace tenant filtering (ADR-0005)."""

    def for_workspace(self, workspace: uuid.UUID | str | Any) -> WorkspaceQuerySet[_ModelT]:
        """Return rows belonging strictly to `workspace` (instance or UUID)."""
        if workspace is None:
            return self.none()
        workspace_id = getattr(workspace, "id", workspace)
        return self.filter(workspace_id=workspace_id)


class WorkspaceManager(models.Manager[_ModelT]):
    """Default manager exposing `.for_workspace()` on tenant-owned models."""

    def get_queryset(self) -> WorkspaceQuerySet[_ModelT]:
        return WorkspaceQuerySet(self.model, using=self._db)

    def for_workspace(self, workspace: uuid.UUID | str | Any) -> WorkspaceQuerySet[_ModelT]:
        """Return rows belonging strictly to `workspace` (instance or UUID)."""
        return self.get_queryset().for_workspace(workspace)


class WorkspaceScopedMixin(models.Model):
    """Abstract base providing a UUID primary key and `for_workspace()` manager."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    objects: WorkspaceManager[Any] = WorkspaceManager()

    class Meta:
        abstract = True


class WorkspaceScopedModel(WorkspaceScopedMixin):
    """Abstract base for standard tenant-owned models cascading on Workspace deletion."""

    workspace = models.ForeignKey(
        "accounts.Workspace",
        on_delete=models.CASCADE,
    )

    class Meta:
        abstract = True
