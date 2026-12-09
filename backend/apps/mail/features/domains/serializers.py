"""Request and response shapes for the Domains endpoints (docs/features/mail/domains.md)."""

from __future__ import annotations

from typing import Any

from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from apps.mail.features.domains.names import InvalidDomainName, normalize_domain_name
from apps.mail.models import Domain

# A starter DMARC policy that only reports and never blocks mail (DM-4).
STARTER_DMARC = "v=DMARC1; p=none;"


class DnsRecordSerializer(serializers.Serializer[Any]):
    """One DNS record the customer copies into their DNS provider."""

    purpose = serializers.ChoiceField(choices=["dkim", "dmarc"])
    type = serializers.ChoiceField(choices=["CNAME", "TXT"])
    name = serializers.CharField()
    value = serializers.CharField()

    def get_fields(self) -> dict[str, serializers.Field[Any, Any, Any, Any]]:
        # `required` is also an attribute of DRF fields, so it is added here, not as a
        # class attribute.
        fields = super().get_fields()
        fields["required"] = serializers.BooleanField(
            help_text="True for records that must exist before the domain can verify."
        )
        return fields


def dns_records(domain: Domain) -> list[dict[str, Any]]:
    """The three Easy DKIM CNAMEs (required) and a starter DMARC record (recommended).

    DMARC sits on the sending domain itself: inboxes look there first, then on the main
    domain, so customers who already have DMARC on their main domain can skip it.
    """
    records: list[dict[str, Any]] = [
        {
            "purpose": "dkim",
            "required": True,
            "type": "CNAME",
            "name": f"{token}._domainkey.{domain.name}",
            "value": f"{token}.dkim.amazonses.com",
        }
        for token in domain.dkim_tokens
    ]
    records.append(
        {
            "purpose": "dmarc",
            "required": False,
            "type": "TXT",
            "name": f"_dmarc.{domain.name}",
            "value": STARTER_DMARC,
        }
    )
    return records


class DomainSerializer(serializers.ModelSerializer[Domain]):
    """A sending domain, its state, and the DNS records to add."""

    records = serializers.SerializerMethodField()

    class Meta:
        model = Domain
        fields = (
            "id",
            "name",
            "status",
            "created_at",
            "verified_at",
            "last_checked_at",
            "records",
        )
        read_only_fields = fields

    @extend_schema_field(DnsRecordSerializer(many=True))
    def get_records(self, obj: Domain) -> list[dict[str, Any]]:
        return dns_records(obj)


class DomainCreateSerializer(serializers.Serializer[Any]):
    """`POST .../domains`: the name to add, checked and normalized."""

    name = serializers.CharField(max_length=300, trim_whitespace=True)

    def validate_name(self, value: str) -> str:
        try:
            return normalize_domain_name(value)
        except InvalidDomainName as exc:
            raise serializers.ValidationError(str(exc)) from exc
