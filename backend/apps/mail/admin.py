"""Django Admin registrations for the mail app."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from django.contrib import admin
from django.http import HttpRequest

from apps.mail.models import Message

if TYPE_CHECKING:
    _MessageAdminBase = admin.ModelAdmin[Message]
else:
    _MessageAdminBase = admin.ModelAdmin


@admin.register(Message)
class MessageAdmin(_MessageAdminBase):
    """Read-only message metadata; bodies are never shown because they may hold codes."""

    list_display = ("created_at", "workspace", "status", "from_email", "subject")
    list_filter = ("status", "stream")
    search_fields = ("from_email", "ses_message_id", "workspace__name")
    fields = (
        "id",
        "workspace",
        "api_key",
        "stream",
        "status",
        "from_name",
        "from_email",
        "to",
        "reply_to",
        "subject",
        "ses_message_id",
        "error_code",
        "error_message",
        "created_at",
        "updated_at",
        "sent_at",
    )
    readonly_fields = fields
    list_select_related = ("workspace",)

    def has_add_permission(self, request: HttpRequest) -> bool:
        del request
        return False

    def has_change_permission(self, request: HttpRequest, obj: Any = None) -> bool:
        del request, obj
        return False

    def has_delete_permission(self, request: HttpRequest, obj: Any = None) -> bool:
        del request, obj
        return False
