from __future__ import annotations

from typing import Any

from rest_framework import serializers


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

    def get_actor_email(self, obj: Any) -> str | None:
        actor = getattr(obj, "actor", None)
        return str(actor.email) if actor is not None else None
