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
from botocore.exceptions import BotoCoreError, ClientError
from django.conf import settings

from apps.mail.models import Message

LAKIO_MESSAGE_ID_HEADER = "X-Lakio-Message-Id"
SES_MESSAGE_TAG = "lakio_message_id"
SMTP_TIMEOUT_SECONDS = 10
_SES_RETRYABLE_CODES = frozenset(
    {"TooManyRequestsException", "Throttling", "ThrottlingException", "InternalFailure"}
)


class DeliveryError(Exception):
    """The transport did not accept the email; `code` and `reason` go on the message."""

    def __init__(self, code: str, reason: str) -> None:
        super().__init__(reason)
        self.code = code
        self.reason = reason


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
    return email


def ses_client() -> Any:
    """Return an SES v2 client; credentials come from the environment only."""
    return boto3.client("sesv2", region_name=settings.AWS_SES_REGION)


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
        error = exc.response.get("Error", {})
        code = "TRANSPORT_ERROR" if error.get("Code") in _SES_RETRYABLE_CODES else "SES_REJECTED"
        raise DeliveryError(code, str(error.get("Message") or error.get("Code"))) from exc
    except BotoCoreError as exc:
        raise DeliveryError("TRANSPORT_ERROR", type(exc).__name__) from exc
    return DeliveryResult(provider_message_id=str(response["MessageId"]))


def _send_with_mailpit(message: Message, email: EmailMessage) -> DeliveryResult:
    try:
        with smtplib.SMTP(
            settings.MAILPIT_SMTP_HOST,
            settings.MAILPIT_SMTP_PORT,
            timeout=SMTP_TIMEOUT_SECONDS,
        ) as smtp:
            smtp.send_message(email, from_addr=message.from_email, to_addrs=list(message.to))
    except (smtplib.SMTPException, OSError) as exc:
        raise DeliveryError("TRANSPORT_ERROR", type(exc).__name__) from exc
    # Mailpit is not SES, so there is no SES message id to record.
    return DeliveryResult(provider_message_id="")


def deliver(message: Message) -> DeliveryResult:
    """Build and send `message` through the transport `MAIL_TRANSPORT` selects."""
    email = build_email(message)
    if settings.MAIL_TRANSPORT == "mailpit":
        return _send_with_mailpit(message, email)
    return _send_with_ses(message, email)
