from __future__ import annotations

from django.conf import settings
from django.db import models

from core.tenancy import WorkspaceScopedModel


class Suppression(WorkspaceScopedModel):
    """One address a workspace must not email (ADR-0023, docs/features/mail/suppressions.md)."""

    class Reason(models.TextChoices):
        MANUAL = "manual", "Added by a member"
        BOUNCE = "bounce", "Hard bounce"
        COMPLAINT = "complaint", "Spam complaint"

    # Lower-case; one row per workspace and address.
    email = models.EmailField()
    reason = models.CharField(max_length=16, choices=Reason.choices)
    # The message whose bounce or complaint added it; empty for manual blocks.
    message = models.ForeignKey(
        "mail.Message",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        default=None,
        related_name="+",
    )
    # Amazon's details (bounce type, server reply, complaint type); never the email body.
    detail = models.JSONField(default=dict, blank=True)
    note = models.CharField(max_length=500, blank=True, default="")
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        default=None,
        related_name="+",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = (
            models.UniqueConstraint(
                fields=["workspace", "email"], name="uniq_suppression_ws_email"
            ),
            models.CheckConstraint(
                condition=models.Q(reason__in=["manual", "bounce", "complaint"]),
                name="suppression_reason_valid",
            ),
        )
        indexes = (
            models.Index(fields=["workspace", "-created_at"], name="idx_suppression_ws_created"),
        )

    def __str__(self) -> str:
        return f"{self.email} ({self.reason})"
