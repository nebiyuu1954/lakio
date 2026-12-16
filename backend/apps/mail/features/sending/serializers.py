"""Request and response shapes for `POST /v1/emails` and `GET /v1/emails/{id}`."""

from __future__ import annotations

import base64
import binascii
import mimetypes
import re
from email.utils import getaddresses
from typing import Any

from django.core.exceptions import ValidationError as DjangoValidationError
from django.core.validators import EmailValidator
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from apps.mail.models.attachment import MAX_ATTACHMENT_TOTAL_BYTES, MAX_ATTACHMENTS, Attachment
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


# File types Amazon SES refuses to send (programs and scripts), refused at once so the
# developer gets a clear error instead of a failed email later (EM-6, ADR-0027).
_BLOCKED_EXTENSION_LIST = """
ade adp app asp bas bat cer chm cmd com cpl crt csh der exe fxp gadget hlp hta inf ins
isp its js jse ksh lib lnk mad maf mag mam maq mar mas mat mau mav maw mda mdb mde mdt
mdw mdz msc msh msh1 msh2 mshxml msh1xml msh2xml msi msp mst ops pcd pif plg prf prg
ps1 ps1xml ps2 ps2xml psc1 psc2 reg scf scr sct shb shs sys tmp url vb vbe vbs vps
vsmacros vss vst vsw vxd ws wsc wsf wsh xnk
"""
BLOCKED_EXTENSIONS = frozenset(_BLOCKED_EXTENSION_LIST.split())
_CONTENT_TYPE = re.compile(r"^[a-z0-9][a-z0-9!#$&^_.+-]{0,126}/[a-z0-9][a-z0-9!#$&^_.+-]{0,126}$")
_CONTENT_ID = re.compile(r"^[A-Za-z0-9._@-]{1,255}$")
_FILENAME_FORBIDDEN = re.compile(r'[\x00-\x1f\x7f"\\/]')


def _clean_filename(value: str) -> str:
    name = value.strip()
    if not name or len(name) > 255:
        raise serializers.ValidationError("Must be 1 to 255 characters.")
    if _FILENAME_FORBIDDEN.search(name):
        raise serializers.ValidationError(
            "Must not contain line breaks, control characters, quotes, or slashes."
        )
    if name.endswith("."):
        raise serializers.ValidationError("Must not end with a dot.")
    extension = name.rpartition(".")[2].lower() if "." in name else ""
    if extension in BLOCKED_EXTENSIONS:
        raise serializers.ValidationError(
            f"Files of type .{extension} cannot be sent: email providers block them."
        )
    return name


class AttachmentSerializer(serializers.Serializer):  # type: ignore[type-arg]
    """One file: its name, its bytes as base64, and optionally its type and placement."""

    filename = serializers.CharField(trim_whitespace=False, max_length=300)
    content = serializers.CharField(
        trim_whitespace=False, help_text="The file's bytes, base64-encoded."
    )
    content_type = serializers.CharField(
        required=False,
        max_length=255,
        help_text="Such as `application/pdf`. Guessed from the file name when left out.",
    )
    disposition = serializers.ChoiceField(
        choices=Attachment.Disposition.choices,
        default=Attachment.Disposition.ATTACHMENT,
        help_text="`inline` for an image the HTML shows with `cid:<content_id>`.",
    )
    content_id = serializers.CharField(
        required=False,
        max_length=255,
        help_text="Required for `inline`: letters, digits, `.`, `_`, `@`, `-`.",
    )

    def validate_filename(self, value: str) -> str:
        return _clean_filename(value)

    def validate_content(self, value: str) -> bytes:
        try:
            data = base64.b64decode("".join(value.split()), validate=True)
        except (binascii.Error, ValueError) as exc:
            raise serializers.ValidationError("Must be valid base64.") from exc
        if not data:
            raise serializers.ValidationError("The file must not be empty.")
        return data

    def validate_content_type(self, value: str) -> str:
        cleaned = value.strip().lower()
        if not _CONTENT_TYPE.match(cleaned):
            raise serializers.ValidationError("Must be a media type such as `application/pdf`.")
        if cleaned.startswith(("multipart/", "message/")):
            # These describe email structure, not a file: they could confuse mail clients.
            raise serializers.ValidationError("A file cannot have a multipart or message type.")
        return cleaned

    def validate_content_id(self, value: str) -> str:
        if not _CONTENT_ID.match(value):
            raise serializers.ValidationError(
                "Use only letters, digits, and the characters . _ @ -"
            )
        return value

    def to_internal_value(self, data: Any) -> dict[str, Any]:
        if isinstance(data, dict):
            unknown = sorted(set(data) - set(self.fields))
            if unknown:
                raise serializers.ValidationError(
                    {name: ["This field is not supported."] for name in unknown}
                )
        result: dict[str, Any] = super().to_internal_value(data)
        return result

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        inline = attrs["disposition"] == Attachment.Disposition.INLINE
        if inline and not attrs.get("content_id"):
            raise serializers.ValidationError({"content_id": ["Required for an inline file."]})
        if not inline and attrs.get("content_id"):
            raise serializers.ValidationError(
                {"content_id": ["Only an inline file has a content_id."]}
            )
        if not attrs.get("content_type"):
            guessed, _ = mimetypes.guess_type(attrs["filename"], strict=False)
            attrs["content_type"] = (guessed or "application/octet-stream").lower()
        return attrs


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
    attachments = serializers.ListField(
        child=AttachmentSerializer(),
        required=False,
        max_length=MAX_ATTACHMENTS,
        help_text="Up to 10 files, 10 MB in total. Not accepted in batch sends.",
    )

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        unknown = sorted(set(self.initial_data) - set(self.fields))
        if unknown:
            raise serializers.ValidationError(
                {name: ["This field is not supported."] for name in unknown}
            )
        attachments = attrs.get("attachments") or []
        if attachments and self.context.get("batch"):
            raise serializers.ValidationError(
                {"attachments": ["Attachments are not accepted in batch sends."]}
            )
        if sum(len(item["content"]) for item in attachments) > MAX_ATTACHMENT_TOTAL_BYTES:
            raise serializers.ValidationError(
                {"attachments": ["Attachments together must be at most 10 MB."]}
            )
        content_ids = [item["content_id"] for item in attachments if item.get("content_id")]
        if len(content_ids) != len(set(content_ids)):
            raise serializers.ValidationError(
                {"attachments": ["Each inline file needs its own content_id."]}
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


class SendBatchSerializer(serializers.Serializer):  # type: ignore[type-arg]
    """Validate a batch: 1-100 emails, each checked like a single send (EM-10).

    Errors name each email by its position (0-based), so the developer can fix all of
    them at once: `{"emails": {"6": {"to": ["..."]}}}`.
    """

    emails = serializers.ListField(child=serializers.DictField(), allow_empty=False)

    def validate_emails(self, value: list[dict[str, Any]]) -> list[dict[str, Any]]:
        from apps.mail.features.sending.services import MAX_BATCH_EMAILS

        if len(value) > MAX_BATCH_EMAILS:
            raise serializers.ValidationError(
                f"A batch may hold at most {MAX_BATCH_EMAILS} emails."
            )
        cleaned: list[dict[str, Any]] = []
        errors: dict[str, Any] = {}
        for index, item in enumerate(value):
            one = SendEmailSerializer(data=item, context={"batch": True})
            if one.is_valid():
                cleaned.append(dict(one.validated_data))
            else:
                errors[str(index)] = one.errors
        if errors:
            raise serializers.ValidationError(errors)
        return cleaned

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        unknown = sorted(set(self.initial_data) - set(self.fields))
        if unknown:
            raise serializers.ValidationError(
                {name: ["This field is not supported."] for name in unknown}
            )
        return attrs


class SendBatchResponseSerializer(serializers.Serializer):  # type: ignore[type-arg]
    """The `202 Accepted` answer to a batch: one entry per email, in the order sent."""

    # Declared this way because `data` is also the name of a serializer property; DRF
    # moves declared fields off the class, so the property still works.
    locals()["data"] = SendEmailResponseSerializer(many=True)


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
