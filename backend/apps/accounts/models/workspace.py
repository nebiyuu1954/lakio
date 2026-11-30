from __future__ import annotations

import uuid

from django.db import models
from django.db.models import Q

from core.tenancy import WorkspaceScopedModel


class Workspace(models.Model):
    """Isolated tenant boundary owning keys, domains, messages, and billing balances."""

    class Status(models.TextChoices):
        SANDBOX = "SANDBOX", "Sandbox"
        PENDING_REVIEW = "PENDING_REVIEW", "Pending Review"
        ACTIVE = "ACTIVE", "Active"
        SUSPENDED = "SUSPENDED", "Suspended"
        ARCHIVED = "ARCHIVED", "Archived"

    class SuspendedReason(models.TextChoices):
        PAYMENT_FAILED = "PAYMENT_FAILED", "Payment Failed"
        EMAIL_REPUTATION = "EMAIL_REPUTATION", "Email Reputation"
        PHISHING_DETECTED = "PHISHING_DETECTED", "Phishing Detected"
        MANUAL = "MANUAL", "Manual"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.SANDBOX,
    )
    # Null distinguishes "not suspended" from empty string (matches database-design.md)
    suspended_reason = models.CharField(  # noqa: DJ001
        max_length=32,
        choices=SuspendedReason.choices,
        null=True,
        blank=True,
        default=None,
    )
    billing_email = models.EmailField(null=True, blank=True, default=None)  # noqa: DJ001
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = (
            models.Index(
                fields=["status"],
                condition=Q(status="SUSPENDED"),
                name="idx_workspace_suspended",
            ),
        )

    def __str__(self) -> str:
        return f"{self.name} ({self.status})"

    @property
    def is_disabled(self) -> bool:
        """Return True when the workspace is suspended or archived (ADR-0008, ADR-0011)."""
        return self.status in {self.Status.SUSPENDED, self.Status.ARCHIVED}

    @property
    def is_writable(self) -> bool:
        """Return True when general workspace state mutations are allowed."""
        return not self.is_disabled


class WorkspaceMembership(WorkspaceScopedModel):
    """Single source of truth for user membership, ownership, and RBAC roles."""

    class Role(models.TextChoices):
        OWNER = "OWNER", "Owner"
        ADMIN = "ADMIN", "Admin"
        DEVELOPER = "DEVELOPER", "Developer"
        ACCOUNTANT = "ACCOUNTANT", "Accountant"
        VIEWER = "VIEWER", "Viewer"

    user = models.ForeignKey(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="workspace_memberships",
    )
    role = models.CharField(max_length=20, choices=Role.choices)
    created_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        default=None,
        related_name="granted_memberships",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = (
            models.UniqueConstraint(
                fields=["user", "workspace"],
                name="uniq_membership_user_workspace",
            ),
            models.UniqueConstraint(
                fields=["workspace"],
                condition=Q(role="OWNER"),
                name="uniq_workspace_single_owner",
            ),
        )

    def __str__(self) -> str:
        return f"{self.user_id} -> {self.workspace_id} ({self.role})"
