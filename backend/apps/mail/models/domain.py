from __future__ import annotations

from django.contrib.postgres.fields import ArrayField
from django.db import models
from django.db.models import Q

from core.tenancy import WorkspaceScopedModel

MAX_DOMAIN_NAME_LENGTH = 253


class Domain(WorkspaceScopedModel):
    """A sending domain and its verification state (docs/features/mail/domains.md)."""

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        VERIFIED = "VERIFIED", "Verified"
        DEGRADED = "DEGRADED", "Degraded"
        FAILED = "FAILED", "Failed"

    # States that may send (ADR-0016) and states that hold the name (ADR-0018).
    SENDING_STATUSES: tuple[str, ...] = (Status.VERIFIED, Status.DEGRADED)
    HOLDING_STATUSES: tuple[str, ...] = (Status.PENDING, Status.VERIFIED, Status.DEGRADED)

    name = models.CharField(max_length=MAX_DOMAIN_NAME_LENGTH)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.PENDING)
    dkim_tokens = ArrayField(models.CharField(max_length=128), default=list, blank=True)
    created_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        default=None,
        related_name="+",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    verified_at = models.DateTimeField(null=True, blank=True, default=None)
    last_checked_at = models.DateTimeField(null=True, blank=True, default=None)

    class Meta:
        indexes = (
            models.Index(
                fields=["status", "last_checked_at"],
                condition=Q(status="PENDING"),
                name="idx_domain_pending",
            ),
        )
        constraints = (
            # One exact name is held by one workspace at a time (ADR-0018, DM-2).
            models.UniqueConstraint(
                fields=["name"],
                condition=Q(status__in=["PENDING", "VERIFIED", "DEGRADED"]),
                name="domain_name_held_once",
            ),
            models.UniqueConstraint(
                fields=["workspace", "name"],
                name="domain_name_once_per_workspace",
            ),
            models.CheckConstraint(
                condition=Q(status__in=["PENDING", "VERIFIED", "DEGRADED", "FAILED"]),
                name="domain_status_valid",
            ),
        )

    def __str__(self) -> str:
        return f"{self.name} ({self.status})"
