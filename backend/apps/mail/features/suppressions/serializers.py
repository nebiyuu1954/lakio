"""Dashboard shapes for the suppression list (docs/features/mail/suppressions.md)."""

from __future__ import annotations

from typing import Any

from rest_framework import serializers

from apps.mail.features.sending.serializers import reject_line_breaks
from apps.mail.models import Suppression


class SuppressionSerializer(serializers.ModelSerializer[Suppression]):
    can_clear = serializers.SerializerMethodField()

    class Meta:
        model = Suppression
        fields = ("id", "email", "reason", "detail", "note", "message", "created_at", "can_clear")
        read_only_fields = fields

    def get_can_clear(self, obj: Suppression) -> bool:
        return obj.reason != Suppression.Reason.COMPLAINT


class SuppressionCreateSerializer(serializers.Serializer[Any]):
    email = serializers.EmailField(max_length=254)
    note = serializers.CharField(max_length=500, required=False, allow_blank=True, default="")

    def validate_email(self, value: str) -> str:
        reject_line_breaks(value)
        return value.strip().lower()
