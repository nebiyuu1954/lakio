from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from django.contrib.postgres.fields import ArrayField
from django.contrib.postgres.indexes import GinIndex
from django.db import models
from django.db.models import Q
from django.utils import timezone

from core.tenancy import WorkspaceScopedModel

if TYPE_CHECKING:
    from apps.accounts.facade import WorkspaceContextDTO


class ApiKey(WorkspaceScopedModel):
    """HMAC-hashed scoped API key (`lk_live_` / `lk_test_`) bound to one workspace."""

    class Environment(models.TextChoices):
        LIVE = "LIVE", "Live"
        TEST = "TEST", "Test"

    class Scope(models.TextChoices):
        FULL_ACCESS = "full_access", "Full Access"
        SENDING_ACCESS = "sending_access", "Sending Access"

    name = models.CharField(max_length=100)
    environment = models.CharField(
        max_length=8,
        choices=Environment.choices,
        default=Environment.LIVE,
    )
    pepper_version = models.PositiveSmallIntegerField(default=1)
    prefix = models.CharField(max_length=16, db_index=True)
    key_hash = models.CharField(max_length=64, unique=True, db_index=True)
    scopes = ArrayField(models.CharField(max_length=32), default=list)
    created_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        default=None,
        related_name="created_api_keys",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_used_at = models.DateTimeField(null=True, blank=True, default=None)
    expires_at = models.DateTimeField(null=True, blank=True, default=None)
    revoked_at = models.DateTimeField(null=True, blank=True, default=None)
    revoked_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        default=None,
        related_name="revoked_api_keys",
    )

    class Meta:
        indexes = (
            GinIndex(fields=["scopes"], name="idx_apikey_scopes_gin"),
            models.Index(
                fields=["revoked_at"],
                condition=Q(revoked_at__isnull=False),
                name="idx_apikey_revoked",
            ),
            models.Index(
                fields=["workspace", "prefix"],
                name="idx_apikey_workspace_prefix",
            ),
        )

    def __str__(self) -> str:
        return f"{self.name} ({self.prefix}...)"

    def is_active(self, *, at: datetime | None = None) -> bool:
        """Return True if the key has not been revoked or expired."""
        now = at or timezone.now()
        return self.revoked_at is None and (self.expires_at is None or self.expires_at > now)

    def to_workspace_ctx(self) -> WorkspaceContextDTO:
        """Return the immutable tenant context consumed by `IsWorkspaceMember` on `/v1`."""
        from apps.accounts import facade

        workspace = self.workspace
        return facade.WorkspaceContextDTO(
            workspace_id=workspace.id,
            workspace_name=workspace.name,
            status=workspace.status,
            suspended_reason=workspace.suspended_reason,
            is_disabled=workspace.is_disabled,
            is_writable=workspace.is_writable,
            role=None,
        )
