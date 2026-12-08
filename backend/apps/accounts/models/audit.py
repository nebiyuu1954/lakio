from __future__ import annotations

from django.db import models

from core.tenancy import WorkspaceScopedMixin


class AuditEvent(WorkspaceScopedMixin):
    """Immutable workspace security and compliance audit trail (PROTECT on workspace)."""

    workspace = models.ForeignKey(
        "accounts.Workspace",
        on_delete=models.PROTECT,
        related_name="audit_events",
    )
    actor = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        default=None,
        related_name="audit_events",
    )
    # Saved when the event happens, so the row still says who acted after the account is deleted.
    actor_email = models.EmailField(blank=True, default="")
    action = models.CharField(max_length=64, db_index=True)
    target_type = models.CharField(max_length=64)
    target_id = models.UUIDField(null=True, blank=True, default=None)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = (
            models.Index(
                fields=["workspace", "-created_at"],
                name="idx_audit_workspace_created",
            ),
        )

    def __str__(self) -> str:
        return f"{self.workspace_id}: {self.action} ({self.target_type})"
