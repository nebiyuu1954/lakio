"""Request and response shapes for `POST /v1/emails` and `GET /v1/emails/{id}`."""

from __future__ import annotations

from email.utils import getaddresses
from typing import Any

from django.core.exceptions import ValidationError as DjangoValidationError
from django.core.validators import EmailValidator
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from apps.mail.models.message import MAX_RECIPIENTS, MAX_SUBJECT_LENGTH, Message

MAX_BODY_BYTES = 1024 * 1024
MAX_ADDRESS_LENGTH = 254
MAX_FROM_NAME_LENGTH = 200
LINE_BREAK_MESSAGE = "Must not contain line breaks."
_DISPLAY_NAME_SPECIALS = set('()<>[]:;@\\,."')

_validate_email = EmailValidator(message="Enter a valid email address.")


def reject_line_breaks(value: str) -> None:
    """Refuse CR or LF in a value that becomes an email header (header injection)."""
    if "\r" in value or "\n" in value:
        raise serializers.ValidationError(LINE_BREAK_MESSAGE)


def _clean_address(value: Any) -> str:
    if not isinstance(value, str):
        raise serializers.ValidationError("Must be a string.")
    reject_line_breaks(value)
    address = value.strip()
    if len(address) > MAX_ADDRESS_LENGTH:
        raise serializers.ValidationError(f"Must be at most {MAX_ADDRESS_LENGTH} characters.")
    try:
        _validate_email(address)
    except DjangoValidationError as exc:
        raise serializers.ValidationError(exc.messages) from exc
    return address


def format_address(name: str, address: str) -> str:
    """Render `Name <address>`, quoting the name when it holds special characters."""
    if not name:
        return address
    if _DISPLAY_NAME_SPECIALS.intersection(name):
        escaped = name.replace("\\", "\\\\").replace('"', '\\"')
        return f'"{escaped}" <{address}>'
    return f"{name} <{address}>"


@extend_schema_field(OpenApiTypes.EMAIL)
class AddressField(serializers.Field):  # type: ignore[type-arg]
    """One plain email address, such as `support@addispay.et`."""

    def to_internal_value(self, data: Any) -> str:
        return _clean_address(data)

    def to_representation(self, value: str) -> str:
        return value


@extend_schema_field({"type": "string", "example": "AddisPay <otp@addispay.et>"})
class FromField(serializers.Field):  # type: ignore[type-arg]
    """`address` or `Name <address>`; returns `(name, address)`."""

    def to_internal_value(self, data: Any) -> tuple[str, str]:
        if not isinstance(data, str):
            raise serializers.ValidationError("Must be a string.")
        reject_line_breaks(data)
        parsed = getaddresses([data])
        if len(parsed) != 1:
            raise serializers.ValidationError("Must be exactly one sender address.")
        name, address = parsed[0]
        if len(name) > MAX_FROM_NAME_LENGTH:
            raise serializers.ValidationError(
                f"The name must be at most {MAX_FROM_NAME_LENGTH} characters."
            )
        return name.strip(), _clean_address(address)

    def to_representation(self, value: tuple[str, str]) -> str:
        return format_address(*value)


@extend_schema_field(
    {
        "oneOf": [
            {"type": "string", "format": "email"},
            {
                "type": "array",
                "items": {"type": "string", "format": "email"},
                "minItems": 1,
                "maxItems": MAX_RECIPIENTS,
            },
        ]
    }
)
class RecipientsField(serializers.Field):  # type: ignore[type-arg]
    """One address, or a list of 1 to 50 addresses."""

    def to_internal_value(self, data: Any) -> list[str]:
        items = [data] if isinstance(data, str) else data
        if not isinstance(items, list):
            raise serializers.ValidationError("Must be an address or a list of addresses.")
        if not 1 <= len(items) <= MAX_RECIPIENTS:
            raise serializers.ValidationError(
                f"Must have between 1 and {MAX_RECIPIENTS} recipients."
            )
        errors: dict[int, Any] = {}
        cleaned: list[str] = []
        for index, item in enumerate(items):
            try:
                cleaned.append(_clean_address(item))
            except serializers.ValidationError as exc:
                errors[index] = exc.detail
        if errors:
            raise serializers.ValidationError(errors)
        return cleaned

    def to_representation(self, value: list[str]) -> list[str]:
        return list(value)


class SendEmailSerializer(serializers.Serializer):  # type: ignore[type-arg]
    """Validate one send request (docs/features/mail/send-email.md#inputs)."""

    locals()["from"] = FromField()
    to = RecipientsField()
    subject = serializers.CharField(
        max_length=MAX_SUBJECT_LENGTH,
        trim_whitespace=False,
        validators=[reject_line_breaks],
    )
    html = serializers.CharField(required=False, allow_blank=True, trim_whitespace=False)
    text = serializers.CharField(required=False, allow_blank=True, trim_whitespace=False)
    reply_to = AddressField(required=False)

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        unknown = sorted(set(self.initial_data) - set(self.fields))
        if unknown:
            raise serializers.ValidationError(
                {name: ["This field is not supported."] for name in unknown}
            )
        if not attrs["subject"].strip():
            raise serializers.ValidationError({"subject": ["This field may not be blank."]})
        html = attrs.get("html", "")
        text = attrs.get("text", "")
        if not html and not text:
            raise serializers.ValidationError(
                {"non_field_errors": ["Provide `html`, `text`, or both."]}
            )
        if len(html.encode()) + len(text.encode()) > MAX_BODY_BYTES:
            raise serializers.ValidationError(
                {"non_field_errors": ["`html` and `text` together must be at most 1 MB."]}
            )
        return attrs


class SendEmailResponseSerializer(serializers.Serializer):  # type: ignore[type-arg]
    """The `202 Accepted` answer to a send."""

    id = serializers.UUIDField()
    status = serializers.ChoiceField(choices=Message.Status.choices)


class MessageErrorSerializer(serializers.Serializer):  # type: ignore[type-arg]
    """Why a message failed."""

    code = serializers.CharField()
    message = serializers.CharField()


class MessageStatusSerializer(serializers.Serializer):  # type: ignore[type-arg]
    """A message's metadata and status; never its body."""

    id = serializers.UUIDField()
    status = serializers.ChoiceField(choices=Message.Status.choices)
    locals()["from"] = serializers.SerializerMethodField(method_name="get_from")
    to = serializers.ListField(child=serializers.EmailField())
    subject = serializers.CharField()
    created_at = serializers.DateTimeField()
    sent_at = serializers.DateTimeField(allow_null=True)
    error = serializers.SerializerMethodField()

    def get_from(self, message: Message) -> str:
        return format_address(message.from_name, message.from_email)

    def get_error(self, message: Message) -> dict[str, str] | None:
        if not message.error_code:
            return None
        return {"code": message.error_code, "message": message.error_message}
