"""Django Admin registrations for the mail app."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from django.contrib import admin
from django.db.models import QuerySet
from django.http import HttpRequest

from apps.mail.features.domains import services as domain_services
from apps.mail.models import Domain, Message

if TYPE_CHECKING:
    _MessageAdminBase = admin.ModelAdmin[Message]
    _DomainAdminBase = admin.ModelAdmin[Domain]
else:
    _MessageAdminBase = admin.ModelAdmin
    _DomainAdminBase = admin.ModelAdmin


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


@admin.register(Domain)
class DomainAdmin(_DomainAdminBase):
    """Read-only sending domains. Deleting one here releases its name (ADR-0018)."""

    list_display = ("name", "workspace", "status", "created_at", "verified_at", "last_checked_at")
    list_filter = ("status",)
    search_fields = ("name", "workspace__name")
    fields = (
        "id",
        "workspace",
        "name",
        "status",
        "dkim_tokens",
        "created_by",
        "created_at",
        "updated_at",
        "verified_at",
        "last_checked_at",
    )
    readonly_fields = fields
    list_select_related = ("workspace",)

    def has_add_permission(self, request: HttpRequest) -> bool:
        del request
        return False

    def has_change_permission(self, request: HttpRequest, obj: Any = None) -> bool:
        del request, obj
        return False

    def delete_model(self, request: HttpRequest, obj: Domain) -> None:
        """Release through the domain rules: audit event, then SES cleanup after commit."""
        domain_services.release_by_staff(obj, staff_user=request.user)

    def delete_queryset(self, request: HttpRequest, queryset: QuerySet[Domain]) -> None:
        for domain in queryset:
            domain_services.release_by_staff(domain, staff_user=request.user)
