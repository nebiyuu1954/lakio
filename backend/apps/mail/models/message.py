from __future__ import annotations

from typing import TYPE_CHECKING

from django.contrib.postgres.fields import ArrayField
from django.db import models
from django.db.models import Q

from core.tenancy import WorkspaceScopedModel

if TYPE_CHECKING:
    from django.db.models.fields.related_descriptors import RelatedManager

    from apps.mail.models.attachment import Attachment

MAX_RECIPIENTS = 50
MAX_SUBJECT_LENGTH = 998


class Message(WorkspaceScopedModel):
    """One outgoing email and its delivery status (docs/features/mail/send-email.md).

    Change `status` only through `features/sending/status.move()` (ADR-0021).
    """

    attachments: RelatedManager[Attachment]

    class Stream(models.TextChoices):
        TRANSACTIONAL = "transactional", "Transactional"

    class Status(models.TextChoices):
        QUEUED = "queued", "Queued"
        SENDING = "sending", "Sending"
        SENT = "sent", "Sent"
        DELIVERED = "delivered", "Delivered"
        BOUNCED = "bounced", "Bounced"
        COMPLAINED = "complained", "Complained"
        FAILED = "failed", "Failed"

    api_key = models.ForeignKey(
        "accounts.ApiKey",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        default=None,
        related_name="+",
    )
    stream = models.CharField(
        max_length=16,
        choices=Stream.choices,
        default=Stream.TRANSACTIONAL,
    )
    from_email = models.EmailField()
    from_name = models.CharField(max_length=200, blank=True, default="")
    to = ArrayField(models.EmailField(), size=MAX_RECIPIENTS)
    reply_to = models.EmailField(blank=True, default="")
    subject = models.CharField(max_length=MAX_SUBJECT_LENGTH)
    html = models.TextField(blank=True, default="")
    text = models.TextField(blank=True, default="")
    status = models.CharField(
        max_length=16,
        choices=Status.choices,
        default=Status.QUEUED,
    )
    ses_message_id = models.CharField(max_length=255, blank=True, default="")
    error_code = models.CharField(max_length=64, blank=True, default="")
    error_message = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    sent_at = models.DateTimeField(null=True, blank=True, default=None)
    # How many times the worker has tried to hand it to the transport (ADR-0026). A retry
    # job only runs if this still matches, so two copies of one retry can never both send.
    send_attempts = models.PositiveSmallIntegerField(default=0)
    # Set when the maintenance sweep erased `html` and `text` (body retention, ADR-0025).
    body_erased_at = models.DateTimeField(null=True, blank=True, default=None)

    class Meta:
        indexes = (
            models.Index(
                fields=["workspace", "-created_at"],
                name="idx_message_ws_created",
            ),
            models.Index(
                fields=["status", "created_at"],
                condition=Q(status__in=["queued", "sending"]),
                name="idx_message_unfinished",
            ),
            models.Index(
                fields=["created_at"],
                condition=Q(body_erased_at__isnull=True),
                name="idx_message_body_kept",
            ),
            models.Index(
                fields=["ses_message_id"],
                condition=~Q(ses_message_id=""),
                name="idx_message_ses_id",
            ),
        )
        constraints = (
            models.CheckConstraint(
                condition=Q(
                    status__in=[
                        "queued",
                        "sending",
                        "sent",
                        "delivered",
                        "bounced",
                        "complained",
                        "failed",
                    ]
                ),
                name="message_status_valid",
            ),
            models.CheckConstraint(
                condition=~Q(html="") | ~Q(text="") | Q(body_erased_at__isnull=False),
                name="message_has_body",
            ),
            models.CheckConstraint(
                condition=Q(to__len__gte=1),
                name="message_has_recipient",
            ),
        )

    def __str__(self) -> str:
        return f"{self.subject} ({self.status})"
