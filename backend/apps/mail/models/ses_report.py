from __future__ import annotations

import uuid

from django.db import models


class SesReport(models.Model):
    """One verified report from Amazon SNS, saved before it is applied (ADR-0022).

    Not workspace-owned: the workspace is unknown until the report is matched to one
    of Lakio's own messages, and every write after that is scoped to the message's
    workspace (docs/features/mail/ses-feedback.md). Staff-only; never shown to members.
    """

    class Outcome(models.TextChoices):
        PENDING = "pending", "Pending"
        APPLIED = "applied", "Applied"
        IGNORED = "ignored", "Ignored"
        NO_MESSAGE = "no_message", "No matching message"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    # SNS's own id for the notification: a repeat of the same report is refused by this.
    sns_message_id = models.CharField(max_length=100, unique=True)
    topic_arn = models.CharField(max_length=256)
    # The SES event inside the SNS envelope (eventType / notificationType and details).
    payload = models.JSONField()
    published_at = models.DateTimeField()
    received_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(null=True, blank=True, default=None)
    outcome = models.CharField(max_length=16, choices=Outcome.choices, default=Outcome.PENDING)

    class Meta:
        indexes = (
            models.Index(
                fields=["received_at"],
                condition=models.Q(processed_at__isnull=True),
                name="idx_sesreport_unprocessed",
            ),
            # Daily retention sweep deletes reports by age (ADR-0025).
            models.Index(fields=["received_at"], name="idx_sesreport_received"),
        )

    def __str__(self) -> str:
        return f"SNS {self.sns_message_id} ({self.outcome})"
