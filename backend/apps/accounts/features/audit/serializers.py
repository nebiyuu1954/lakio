from __future__ import annotations

from typing import Any

from rest_framework import serializers

from apps.accounts.features.audit.services import PLATFORM_ACTOR


class AuditEventSerializer(serializers.Serializer[Any]):
    """Read-only representation of an immutable workspace audit event."""

    id = serializers.UUIDField(read_only=True)
    actor_id = serializers.UUIDField(read_only=True, allow_null=True)
    actor_email = serializers.SerializerMethodField()
    action = serializers.CharField(read_only=True)
    target_type = serializers.CharField(read_only=True)
    target_id = serializers.UUIDField(read_only=True, allow_null=True)
    metadata = serializers.DictField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)

    def to_representation(self, instance: Any) -> dict[str, Any]:
        data: dict[str, Any] = super().to_representation(instance)
        if (getattr(instance, "metadata", None) or {}).get("by") == PLATFORM_ACTOR:
            # Lakio staff act as "Lakio team"; never reveal which staff account it was.
            data["actor_id"] = None
            data["actor_email"] = None
        return data

    def get_actor_email(self, obj: Any) -> str | None:
        saved = getattr(obj, "actor_email", "")
        if saved:
            return str(saved)
        actor = getattr(obj, "actor", None)
        return str(actor.email) if actor is not None else None
