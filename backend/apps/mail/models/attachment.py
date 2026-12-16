from __future__ import annotations

from django.db import models

from core.tenancy import WorkspaceScopedModel

MAX_ATTACHMENTS = 10
MAX_ATTACHMENT_TOTAL_BYTES = 10 * 1024 * 1024


class Attachment(WorkspaceScopedModel):
    """One file sent with a message (docs/features/mail/attachments.md, ADR-0027).

    The bytes live in private file storage under `storage_key`, never in the database.
    When the message's content is erased, the file is deleted and `storage_key` is
    emptied; the name, type and size stay as a record of what was sent.
    """

    class Disposition(models.TextChoices):
        ATTACHMENT = "attachment", "Attachment"
        INLINE = "inline", "Inline"

    message = models.ForeignKey(
        "mail.Message", on_delete=models.CASCADE, related_name="attachments"
    )
    position = models.PositiveSmallIntegerField()
    filename = models.CharField(max_length=255)
    content_type = models.CharField(max_length=255)
    size = models.PositiveIntegerField()
    disposition = models.CharField(
        max_length=16, choices=Disposition.choices, default=Disposition.ATTACHMENT
    )
    # For an inline image: the name the HTML refers to as `cid:<content_id>`.
    content_id = models.CharField(max_length=255, blank=True, default="")
    storage_key = models.CharField(max_length=512, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = (
            models.UniqueConstraint(
                fields=["message", "position"], name="uniq_attachment_message_position"
            ),
        )

    def __str__(self) -> str:
        return self.filename
