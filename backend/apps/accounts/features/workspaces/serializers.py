from __future__ import annotations

from typing import Any

from rest_framework import serializers

from apps.accounts.models import WorkspaceInvitation

ASSIGNABLE_MEMBER_ROLES = tuple(WorkspaceInvitation.Role.choices)


class WorkspaceSerializer(serializers.Serializer[Any]):
    """Read-only serializer for workspace summary and detail responses."""

    id = serializers.UUIDField(source="workspace.id", read_only=True)
    name = serializers.CharField(source="workspace.name", read_only=True)
    status = serializers.CharField(source="workspace.status", read_only=True)
    suspended_reason = serializers.CharField(
        source="workspace.suspended_reason",
        read_only=True,
        allow_null=True,
    )
    billing_email = serializers.EmailField(
        source="workspace.billing_email",
        read_only=True,
        allow_null=True,
    )
    role = serializers.CharField(read_only=True)
    member_count = serializers.IntegerField(read_only=True)
    api_key_count = serializers.IntegerField(read_only=True)
    created_at = serializers.DateTimeField(source="workspace.created_at", read_only=True)
    updated_at = serializers.DateTimeField(source="workspace.updated_at", read_only=True)


class WorkspaceCreateSerializer(serializers.Serializer[dict[str, Any]]):
    """Input serializer for creating a SANDBOX workspace."""

    name = serializers.CharField(max_length=100)
    billing_email = serializers.EmailField(required=False, allow_null=True)

    def validate_name(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Workspace name cannot be blank.")
        return cleaned


class WorkspaceUpdateSerializer(serializers.Serializer[dict[str, Any]]):
    """Input serializer for updating workspace settings."""

    name = serializers.CharField(max_length=100, required=False)
    billing_email = serializers.EmailField(required=False, allow_null=True)

    def validate_name(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Workspace name cannot be blank.")
        return cleaned


class WorkspaceArchiveResponseSerializer(serializers.Serializer[Any]):
    """Response confirming workspace archival and automatic credential revocations."""

    id = serializers.UUIDField(read_only=True)
    status = serializers.CharField(read_only=True)
    revoked_api_keys_count = serializers.IntegerField(read_only=True)
    revoked_invitations_count = serializers.IntegerField(read_only=True)


class TransferOwnershipSerializer(serializers.Serializer[dict[str, Any]]):
    """Input serializer for transferring workspace OWNER role."""

    target_member_id = serializers.UUIDField()


class TransferOwnershipResponseSerializer(serializers.Serializer[Any]):
    """Response returned after atomic ownership transfer."""

    workspace_id = serializers.UUIDField(read_only=True)
    new_owner_member_id = serializers.UUIDField(read_only=True)
    previous_owner_role = serializers.CharField(read_only=True)


class WorkspaceMemberSerializer(serializers.Serializer[Any]):
    """Read-only workspace membership details."""

    id = serializers.UUIDField(read_only=True)
    user_id = serializers.UUIDField(read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)
    role = serializers.CharField(read_only=True)
    # When they last signed in to the dashboard; null if they never have.
    last_login_at = serializers.DateTimeField(
        source="user.last_login", read_only=True, allow_null=True
    )
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)


class MemberRoleUpdateSerializer(serializers.Serializer[dict[str, Any]]):
    """Input serializer for updating a non-OWNER member's role."""

    role = serializers.ChoiceField(choices=ASSIGNABLE_MEMBER_ROLES)


class MemberRemoveSerializer(serializers.Serializer[dict[str, Any]]):
    """Optional input serializer for selective API key revocation during member removal."""

    revoke_key_ids = serializers.ListField(
        child=serializers.UUIDField(),
        required=False,
        default=list,
    )


class MemberRemoveResponseSerializer(serializers.Serializer[Any]):
    """Receipt returned after removing a member (`ADR-0011`)."""

    removed_member_id = serializers.UUIDField(read_only=True)
    revoked_key_ids = serializers.ListField(child=serializers.UUIDField(), read_only=True)


class MemberCreatedKeySerializer(serializers.Serializer[Any]):
    """Read-only metadata for active API keys created by a departing member."""

    id = serializers.UUIDField(read_only=True)
    name = serializers.CharField(read_only=True)
    environment = serializers.CharField(read_only=True)
    prefix = serializers.CharField(read_only=True)
    scopes = serializers.ListField(child=serializers.CharField(), read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
