"""Build a message's raw email and hand it to SES or the local Mailpit stand-in."""

from __future__ import annotations

import smtplib
from dataclasses import dataclass
from email.headerregistry import Address
from email.message import EmailMessage
from email.policy import SMTP
from email.utils import formatdate, make_msgid
from typing import Any

import boto3
from botocore.config import Config
from botocore.exceptions import (
    BotoCoreError,
    ClientError,
    ConnectTimeoutError,
    EndpointConnectionError,
)
from django.conf import settings

from apps.mail.models import Attachment, Message
from core import storage

LAKIO_MESSAGE_ID_HEADER = "X-Lakio-Message-Id"
SES_MESSAGE_TAG = "lakio_message_id"
SMTP_TIMEOUT_SECONDS = 10
SEND_OUTCOME_UNKNOWN = "SEND_OUTCOME_UNKNOWN"

# Amazon is busy or briefly down and did not take the email: safe to try again (EM-7).
_SES_BUSY_CODES = frozenset(
    {
        "TooManyRequestsException",
        "Throttling",
        "ThrottlingException",
        "InternalFailure",
        "ServiceUnavailable",
        "ServiceUnavailableException",
    }
)
# The account's 24-hour quota is used up: trying again within minutes cannot help.
_DAILY_QUOTA_HINT = "daily message quota"

# Lakio alone decides what is retried, so Amazon's toolkit must never retry on its own:
# it would also retry a timeout after Amazon may already have taken the email.
_SES_CLIENT_CONFIG = Config(
    retries={"total_max_attempts": 1, "mode": "standard"},
    connect_timeout=5,
    read_timeout=20,
)


class DeliveryError(Exception):
    """The transport did not take the email; `code` and `reason` go on the message.

    `outcome` says what the worker may do next (ADR-0026):
    - "retry": the email certainly did not reach the transport; try again later.
    - "permanent": trying again cannot help.
    - "unknown": the transport may have taken it; never send again.
    """

    RETRY = "retry"
    PERMANENT = "permanent"
    UNKNOWN = "unknown"

    def __init__(self, code: str, reason: str, outcome: str = PERMANENT) -> None:
        super().__init__(reason)
        self.code = code
        self.reason = reason
        self.outcome = outcome


@dataclass(frozen=True)
class DeliveryResult:
    """What the transport returned for an accepted email."""

    provider_message_id: str


def _address(name: str, email: str) -> Address:
    local, _, domain = email.rpartition("@")
    return Address(display_name=name, username=local, domain=domain)


def build_email(message: Message) -> EmailMessage:
    """Return the standard email (RFC 5322) for `message`, ready to send as raw bytes."""
    email = EmailMessage(policy=SMTP)
    sender_domain = message.from_email.rpartition("@")[2]
    email["From"] = _address(message.from_name, message.from_email)
    email["To"] = [_address("", recipient) for recipient in message.to]
    email["Subject"] = message.subject
    if message.reply_to:
        email["Reply-To"] = _address("", message.reply_to)
    email["Date"] = formatdate(localtime=False, usegmt=True)
    email["Message-ID"] = make_msgid(domain=sender_domain)
    email[LAKIO_MESSAGE_ID_HEADER] = str(message.id)

    if message.text and message.html:
        email.set_content(message.text)
        email.add_alternative(message.html, subtype="html")
    elif message.html:
        email.set_content(message.html, subtype="html")
    else:
        email.set_content(message.text)
    _add_attachments(email, message)
    return email


def _read_file(attachment: Attachment) -> bytes:
    if not attachment.storage_key:
        raise DeliveryError("ATTACHMENT_MISSING", f"{attachment.filename} was erased")
    try:
        return storage.get_object(key=attachment.storage_key)
    except storage.StorageObjectMissingError as exc:
        raise DeliveryError("ATTACHMENT_MISSING", f"{attachment.filename} is missing") from exc
    except storage.StorageError as exc:
        # File storage is briefly unreachable; Amazon has not been asked yet.
        raise DeliveryError("STORAGE_ERROR", str(exc), DeliveryError.RETRY) from exc


def _add_attachments(email: EmailMessage, message: Message) -> None:
    """Add the message's files: inline images beside the HTML, the rest as attachments."""
    attachments = list(
        Attachment.objects.for_workspace(message.workspace_id)
        .filter(message_id=message.id)
        .order_by("position")
    )
    html_part = email.get_body(preferencelist=("html",)) if message.html else None
    for attachment in attachments:
        data = _read_file(attachment)
        maintype, _, subtype = attachment.content_type.partition("/")
        options: dict[str, Any] = {
            "maintype": maintype,
            "subtype": subtype,
            "filename": attachment.filename,
        }
        if attachment.disposition == Attachment.Disposition.INLINE and html_part is not None:
            html_part.add_related(
                data, cid=f"<{attachment.content_id}>", disposition="inline", **options
            )
        else:
            email.add_attachment(data, **options)


def ses_client() -> Any:
    """Return an SES v2 client; credentials come from the environment only."""
    return boto3.client("sesv2", region_name=settings.AWS_SES_REGION, config=_SES_CLIENT_CONFIG)


def _send_with_ses(message: Message, email: EmailMessage) -> DeliveryResult:
    request: dict[str, Any] = {
        "FromEmailAddress": message.from_email,
        "Destination": {"ToAddresses": list(message.to)},
        "Content": {"Raw": {"Data": email.as_bytes()}},
        "EmailTags": [{"Name": SES_MESSAGE_TAG, "Value": str(message.id)}],
    }
    if settings.AWS_SES_CONFIGURATION_SET:
        # Delivery reports flow only for sends through the configuration set (ADR-0022).
        request["ConfigurationSetName"] = settings.AWS_SES_CONFIGURATION_SET
    try:
        response = ses_client().send_email(**request)
    except ClientError as exc:
        raise _classify_client_error(exc) from exc
    except (EndpointConnectionError, ConnectTimeoutError) as exc:
        # The connection never opened, so Amazon cannot have the email.
        raise DeliveryError("TRANSPORT_ERROR", type(exc).__name__, DeliveryError.RETRY) from exc
    except BotoCoreError as exc:
        # A read timeout or dropped connection after the request went out: Amazon may
        # have taken it. Anything else here (such as missing credentials) is a setup fault.
        name = type(exc).__name__
        if name in {"ReadTimeoutError", "ConnectionClosedError"}:
            raise DeliveryError(SEND_OUTCOME_UNKNOWN, name, DeliveryError.UNKNOWN) from exc
        raise DeliveryError("TRANSPORT_ERROR", name) from exc
    return DeliveryResult(provider_message_id=str(response["MessageId"]))


def _classify_client_error(exc: ClientError) -> DeliveryError:
    """Sort an answer from Amazon into retry, permanent, or (never here) unknown."""
    error = exc.response.get("Error", {})
    code = str(error.get("Code") or "")
    reason = str(error.get("Message") or code)
    status_code = int(exc.response.get("ResponseMetadata", {}).get("HTTPStatusCode") or 0)
    if _DAILY_QUOTA_HINT in reason.lower():
        return DeliveryError("SES_DAILY_QUOTA_EXCEEDED", reason)
    if code in _SES_BUSY_CODES or status_code >= 500:
        return DeliveryError("TRANSPORT_ERROR", reason, DeliveryError.RETRY)
    return DeliveryError("SES_REJECTED", reason)


def _send_with_mailpit(message: Message, email: EmailMessage) -> DeliveryResult:
    try:
        with smtplib.SMTP(
            settings.MAILPIT_SMTP_HOST,
            settings.MAILPIT_SMTP_PORT,
            timeout=SMTP_TIMEOUT_SECONDS,
        ) as smtp:
            smtp.send_message(email, from_addr=message.from_email, to_addrs=list(message.to))
    except (smtplib.SMTPException, OSError) as exc:
        # Local development only: a duplicate in Mailpit is harmless, so always retry.
        raise DeliveryError("TRANSPORT_ERROR", type(exc).__name__, DeliveryError.RETRY) from exc
    # Mailpit is not SES, so there is no SES message id to record.
    return DeliveryResult(provider_message_id="")


def deliver(message: Message) -> DeliveryResult:
    """Build and send `message` through the transport `MAIL_TRANSPORT` selects."""
    email = build_email(message)
    if settings.MAIL_TRANSPORT == "mailpit":
        return _send_with_mailpit(message, email)
    return _send_with_ses(message, email)
