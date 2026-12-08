from __future__ import annotations

from typing import TYPE_CHECKING, Any

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.db import transaction
from django.http import HttpRequest

from apps.accounts.features.workspaces.services import record_staff_review_decision
from apps.accounts.models import (
    ApiKey,
    AuditEvent,
    User,
    Workspace,
    WorkspaceInvitation,
    WorkspaceMembership,
)

if TYPE_CHECKING:
    _BaseUserAdmin = BaseUserAdmin[User]
    _WorkspaceAdminBase = admin.ModelAdmin[Workspace]
    _MembershipAdminBase = admin.ModelAdmin[WorkspaceMembership]
    _InvitationAdminBase = admin.ModelAdmin[WorkspaceInvitation]
    _ApiKeyAdminBase = admin.ModelAdmin[ApiKey]
    _AuditEventAdminBase = admin.ModelAdmin[AuditEvent]
else:
    _BaseUserAdmin = BaseUserAdmin
    _WorkspaceAdminBase = admin.ModelAdmin
    _MembershipAdminBase = admin.ModelAdmin
    _InvitationAdminBase = admin.ModelAdmin
    _ApiKeyAdminBase = admin.ModelAdmin
    _AuditEventAdminBase = admin.ModelAdmin


@admin.register(User)
class UserAdmin(_BaseUserAdmin):
    """Admin configuration for email-based User accounts."""

    ordering = ("email",)
    list_display = ("email", "is_active", "is_staff", "email_verified_at", "created_at")
    list_filter = ("is_active", "is_staff", "is_superuser")
    search_fields = ("email",)
    readonly_fields = ("id", "last_login", "created_at", "updated_at")
    fieldsets = (
        (None, {"fields": ("id", "email", "password")}),
        (
            "Verification & Terms",
            {"fields": ("email_verified_at", "terms_accepted_at", "terms_version")},
        ),
        (
            "Permissions",
            {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")},
        ),
        ("Timestamps", {"fields": ("last_login", "created_at", "updated_at")}),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("email", "password1", "password2", "is_staff", "is_active"),
            },
        ),
    )


@admin.register(Workspace)
class WorkspaceAdmin(_WorkspaceAdminBase):
    """Admin configuration for Workspace lifecycle management."""

    list_display = ("name", "status", "suspended_reason", "billing_email", "created_at")
    list_filter = ("status", "suspended_reason")
    search_fields = ("name", "billing_email")
    readonly_fields = ("id", "created_at", "updated_at")

    def save_model(self, request: HttpRequest, obj: Workspace, form: Any, change: bool) -> None:
        """Save, and log a go-live approval or rejection as "Lakio team" in the audit trail."""
        with transaction.atomic():
            previous_status = (
                Workspace.objects.select_for_update()
                .filter(pk=obj.pk)
                .values_list("status", flat=True)
                .first()
                if change
                else None
            )
            super().save_model(request, obj, form, change)
            if previous_status is not None and previous_status != obj.status:
                assert isinstance(request.user, User)
                record_staff_review_decision(
                    workspace_id=obj.id,
                    staff_user=request.user,
                    from_status=previous_status,
                    to_status=obj.status,
                )


@admin.register(WorkspaceMembership)
class WorkspaceMembershipAdmin(_MembershipAdminBase):
    """Admin configuration for workspace memberships and roles."""

    list_display = ("workspace", "user", "role", "created_at")
    list_filter = ("role",)
    search_fields = ("workspace__name", "user__email")
    readonly_fields = ("id", "created_at", "updated_at")
    autocomplete_fields = ("workspace", "user", "created_by")


@admin.register(WorkspaceInvitation)
class WorkspaceInvitationAdmin(_InvitationAdminBase):
    """Admin configuration for workspace invitations (token_hash read-only)."""

    list_display = ("email", "workspace", "role", "expires_at", "accepted_at", "revoked_at")
    list_filter = ("role",)
    search_fields = ("email", "workspace__name")
    readonly_fields = ("id", "token_hash", "created_at")
    autocomplete_fields = ("workspace", "invited_by")


@admin.register(ApiKey)
class ApiKeyAdmin(_ApiKeyAdminBase):
    """Admin configuration for API key metadata (key_hash protected)."""

    list_display = (
        "name",
        "workspace",
        "environment",
        "prefix",
        "pepper_version",
        "last_used_at",
        "revoked_at",
    )
    list_filter = ("environment", "pepper_version")
    search_fields = ("name", "prefix", "workspace__name")
    readonly_fields = (
        "id",
        "prefix",
        "key_hash",
        "pepper_version",
        "last_used_at",
        "created_at",
        "updated_at",
    )
    autocomplete_fields = ("workspace", "created_by", "revoked_by")


@admin.register(AuditEvent)
class AuditEventAdmin(_AuditEventAdminBase):
    """Read-only Django Admin view preserving AuditEvent immutability."""

    list_display = ("created_at", "workspace", "action", "target_type", "actor_email")
    list_filter = ("action", "target_type")
    search_fields = ("action", "target_type", "workspace__name", "actor_email")
    readonly_fields = (
        "id",
        "workspace",
        "actor",
        "actor_email",
        "action",
        "target_type",
        "target_id",
        "metadata",
        "created_at",
    )

    def has_add_permission(self, request: HttpRequest) -> bool:
        return False

    def has_change_permission(
        self,
        request: HttpRequest,
        obj: Any = None,
    ) -> bool:
        return False

    def has_delete_permission(
        self,
        request: HttpRequest,
        obj: Any = None,
    ) -> bool:
        return False
