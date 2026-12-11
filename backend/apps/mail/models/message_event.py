from __future__ import annotations

from django.db import models

from core.tenancy import WorkspaceScopedModel


class MessageEvent(WorkspaceScopedModel):
    """What happened to one message for one address: the message's timeline (ADR-0022)."""

    class Kind(models.TextChoices):
        DELIVERED = "delivered", "Delivered"
        BOUNCED = "bounced", "Bounced"
        SOFT_BOUNCED = "soft_bounced", "Soft bounce"
        COMPLAINED = "complained", "Complained"

    message = models.ForeignKey("mail.Message", on_delete=models.CASCADE, related_name="events")
    report = models.ForeignKey(
        "mail.SesReport",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        default=None,
        related_name="+",
    )
    kind = models.CharField(max_length=16, choices=Kind.choices)
    recipient = models.EmailField()
    # Amazon's details: bounce type and sub-type, the receiving server's reply,
    # complaint type. Never the email body.
    detail = models.JSONField(default=dict, blank=True)
    # Sent to Amazon's mailbox simulator: real for testing, never counted in reputation.
    simulated = models.BooleanField(default=False)
    occurred_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = (
            # Applying the same report twice adds nothing.
            models.UniqueConstraint(
                fields=["report", "recipient", "kind"],
                name="uniq_message_event_report_recipient",
            ),
        )
        indexes = (
            models.Index(fields=["message", "occurred_at"], name="idx_msgevent_message_time"),
            models.Index(
                fields=["workspace", "kind", "-occurred_at"], name="idx_msgevent_ws_kind_time"
            ),
        )

    def __str__(self) -> str:
        return f"{self.kind} {self.recipient}"
