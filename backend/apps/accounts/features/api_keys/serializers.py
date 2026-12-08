from __future__ import annotations

from typing import Any

from rest_framework import serializers

from apps.accounts.models import ApiKey


class ApiKeySerializer(serializers.Serializer[Any]):
    """Read-only API key metadata (never exposes `key_hash` or the raw secret)."""

    id = serializers.UUIDField(read_only=True)
    name = serializers.CharField(read_only=True)
    environment = serializers.CharField(read_only=True)
    prefix = serializers.CharField(read_only=True)
    scopes = serializers.ListField(child=serializers.CharField(), read_only=True)
    created_by_email = serializers.EmailField(
        source="created_by.email",
        read_only=True,
        allow_null=True,
    )
    created_at = serializers.DateTimeField(read_only=True)
    last_used_at = serializers.DateTimeField(read_only=True, allow_null=True)
    expires_at = serializers.DateTimeField(read_only=True, allow_null=True)
    revoked_at = serializers.DateTimeField(read_only=True, allow_null=True)
    revoked_by_email = serializers.EmailField(
        source="revoked_by.email",
        read_only=True,
        allow_null=True,
    )


class ApiKeyCreateSerializer(serializers.Serializer[dict[str, Any]]):
    """Input serializer for minting a scoped `lk_live_` / `lk_test_` API key."""

    name = serializers.CharField(max_length=100)
    environment = serializers.ChoiceField(choices=tuple(ApiKey.Environment.choices))
    scopes = serializers.ListField(
        child=serializers.ChoiceField(choices=tuple(ApiKey.Scope.choices)),
        allow_empty=False,
    )
    expires_in_days = serializers.IntegerField(
        required=False,
        allow_null=True,
        default=None,
        min_value=1,
        max_value=3650,
        help_text=("Number of days until the key expires. Omit or send null for no expiry."),
    )

    def validate_name(self, value: str) -> str:
        """Trim the caller-supplied label and reject blank names."""
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("API key name cannot be blank.")
        return cleaned

    def validate_scopes(self, value: list[str]) -> list[str]:
        """Collapse duplicates, then require exactly one access level (ADR-0017)."""
        scopes = list(dict.fromkeys(value))
        if len(scopes) != 1:
            raise serializers.ValidationError(
                "Choose one access level: sending_access or full_access."
            )
        return scopes


class ApiKeyCreatedSerializer(ApiKeySerializer):
    """Creation response adding the raw `secret`, revealed exactly once."""

    secret = serializers.SerializerMethodField()

    def get_secret(self, obj: ApiKey) -> str:
        """Return the one-time raw key from serializer context (never persisted)."""
        del obj
        return str(self.context["secret"])
