from __future__ import annotations

from typing import Any

from rest_framework import serializers

from apps.accounts.models import WorkspaceInvitation


class WorkspaceInvitationSerializer(serializers.Serializer[Any]):
    """Read-only invitation metadata (never exposes `token_hash`)."""

    id = serializers.UUIDField(read_only=True)
    email = serializers.EmailField(read_only=True)
    role = serializers.CharField(read_only=True)
    invited_by_email = serializers.SerializerMethodField()
    expires_at = serializers.DateTimeField(read_only=True)
    accepted_at = serializers.DateTimeField(read_only=True, allow_null=True)
    revoked_at = serializers.DateTimeField(read_only=True, allow_null=True)
    created_at = serializers.DateTimeField(read_only=True)

    def get_invited_by_email(self, obj: Any) -> str | None:
        invited_by = getattr(obj, "invited_by", None)
        return str(invited_by.email) if invited_by is not None else None


class InvitationCreateSerializer(serializers.Serializer[dict[str, Any]]):
    """Input serializer for inviting a teammate to a workspace."""

    email = serializers.EmailField()
    role = serializers.ChoiceField(choices=tuple(WorkspaceInvitation.Role.choices))


class InvitationAcceptSerializer(serializers.Serializer[dict[str, Any]]):
    """Input serializer for accepting a single-use invitation link."""

    token = serializers.CharField(trim_whitespace=True)


class InvitationAcceptResponseSerializer(serializers.Serializer[Any]):
    """Confirmation returned after accepting an invitation."""

    workspace_id = serializers.UUIDField(read_only=True)
    workspace_name = serializers.CharField(read_only=True)
    role = serializers.CharField(read_only=True)
    accepted_at = serializers.DateTimeField(read_only=True)
