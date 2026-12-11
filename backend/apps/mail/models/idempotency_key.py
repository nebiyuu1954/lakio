from __future__ import annotations

from django.db import models

from core.tenancy import WorkspaceScopedModel

MAX_KEY_LENGTH = 255


class IdempotencyKey(WorkspaceScopedModel):
    """One remembered `Idempotency-Key` and the answer it produced (ADR-0020).

    The row is saved in the same transaction as the message it created, so a key is
    remembered exactly when its email was accepted (docs/features/mail/idempotency.md).
    """

    key = models.CharField(max_length=MAX_KEY_LENGTH)
    # SHA-256 of the method, path, and canonical JSON body: a retry must match it.
    request_fingerprint = models.CharField(max_length=64)
    # Filled in the same transaction that creates the row; never null once committed.
    response_status_code = models.PositiveSmallIntegerField(null=True, default=None)
    response_body = models.JSONField(null=True, default=None)
    message = models.ForeignKey(
        "mail.Message",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        default=None,
        related_name="+",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    class Meta:
        constraints = (
            models.UniqueConstraint(
                fields=["workspace", "key"],
                name="uniq_idempotency_key_ws_key",
            ),
        )
        indexes = (models.Index(fields=["expires_at"], name="idx_idempotency_key_expires"),)

    def __str__(self) -> str:
        return f"{self.key} ({self.workspace_id})"
