"""Dashboard shapes for the Logs page (docs/features/mail/logs.md)."""

from __future__ import annotations

from typing import Any

from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from apps.mail.models import Attachment, Message, MessageEvent


class EmailListItemSerializer(serializers.ModelSerializer[Message]):
    class Meta:
        model = Message
        fields = (
            "id",
            "from_email",
            "to",
            "subject",
            "status",
            "error_code",
            "created_at",
            "sent_at",
        )
        read_only_fields = fields


class EmailEventSerializer(serializers.ModelSerializer[MessageEvent]):
    class Meta:
        model = MessageEvent
        fields = ("id", "kind", "recipient", "detail", "simulated", "occurred_at")
        read_only_fields = fields


class EmailAttachmentSerializer(serializers.ModelSerializer[Attachment]):
    """A file sent with the email: its name, type and size, never its bytes."""

    erased = serializers.SerializerMethodField()

    class Meta:
        model = Attachment
        fields = ("filename", "content_type", "size", "disposition", "erased")
        read_only_fields = fields

    def get_erased(self, obj: Attachment) -> bool:
        return not obj.storage_key


class EmailDetailSerializer(serializers.ModelSerializer[Message]):
    """One email and its timeline.

    `html`, `text` and `attachments` are null when the role may not read email content:
    file names can hold personal data too (ADR-0024).
    """

    events = EmailEventSerializer(many=True, read_only=True)
    content_visible = serializers.SerializerMethodField()
    html = serializers.SerializerMethodField()
    text = serializers.SerializerMethodField()
    attachments = serializers.SerializerMethodField()

    class Meta:
        model = Message
        fields = (
            "id",
            "stream",
            "from_email",
            "from_name",
            "to",
            "reply_to",
            "subject",
            "status",
            "error_code",
            "error_message",
            "created_at",
            "sent_at",
            "updated_at",
            "body_erased_at",
            "content_visible",
            "html",
            "text",
            "attachments",
            "events",
        )
        read_only_fields = fields

    def _visible(self) -> bool:
        return bool(self.context.get("content_visible", False))

    def get_content_visible(self, obj: Message) -> bool:
        del obj
        return self._visible()

    @extend_schema_field(EmailAttachmentSerializer(many=True, allow_null=True))
    def get_attachments(self, obj: Message) -> list[dict[str, Any]] | None:
        if not self._visible():
            return None
        return list(EmailAttachmentSerializer(obj.attachments.all(), many=True).data)

    def get_html(self, obj: Message) -> str | None:
        return obj.html if self._visible() else None

    def get_text(self, obj: Message) -> str | None:
        return obj.text if self._visible() else None
