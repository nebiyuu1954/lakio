"""Checks an Amazon SNS message must pass before Lakio believes it (ADR-0022).

Order: shape, topic, age, certificate address, signature. The cheap checks run first,
so a forged request costs Lakio almost nothing. Amazon's documentation for the
signature format: "Verifying the signatures of Amazon SNS messages".
"""

from __future__ import annotations

import base64
import binascii
import re
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any
from urllib.parse import urlsplit

from cryptography import x509
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from django.conf import settings
from django.core.cache import cache
from django.utils import timezone

MAX_AGE = timedelta(hours=1)
MAX_CLOCK_SKEW = timedelta(minutes=5)
CERT_CACHE_SECONDS = 24 * 60 * 60
FETCH_TIMEOUT_SECONDS = 5
MAX_CERT_BYTES = 16 * 1024
# Amazon's own SNS hosts only, e.g. sns.eu-west-1.amazonaws.com.
SNS_HOST = re.compile(r"^sns\.[a-z0-9-]+\.amazonaws\.com(\.cn)?$")

NOTIFICATION = "Notification"
SUBSCRIPTION_CONFIRMATION = "SubscriptionConfirmation"
UNSUBSCRIBE_CONFIRMATION = "UnsubscribeConfirmation"

_SIGNED_FIELDS = {
    NOTIFICATION: ("Message", "MessageId", "Subject", "Timestamp", "TopicArn", "Type"),
    SUBSCRIPTION_CONFIRMATION: (
        "Message",
        "MessageId",
        "SubscribeURL",
        "Timestamp",
        "Token",
        "TopicArn",
        "Type",
    ),
}
_SIGNED_FIELDS[UNSUBSCRIBE_CONFIRMATION] = _SIGNED_FIELDS[SUBSCRIPTION_CONFIRMATION]
_HASHES: dict[str, type[hashes.HashAlgorithm]] = {"1": hashes.SHA1, "2": hashes.SHA256}


class RejectedReport(Exception):
    """The message failed a check; `code` says which, and nothing is saved."""

    def __init__(self, code: str, status: int = 403) -> None:
        super().__init__(code)
        self.code = code
        self.status = status


@dataclass(frozen=True)
class VerifiedEnvelope:
    """An SNS message that passed every check."""

    type: str
    message_id: str
    topic_arn: str
    published_at: datetime
    message: str
    subscribe_url: str


def is_amazon_sns_url(url: str) -> bool:
    """Whether `url` is HTTPS on one of Amazon's SNS hosts (no other host is ever fetched)."""
    parts = urlsplit(url)
    return (
        parts.scheme == "https"
        and parts.port is None
        and parts.username is None
        and SNS_HOST.match(parts.hostname or "") is not None
    )


def verify(envelope: Any, *, now: datetime | None = None) -> VerifiedEnvelope:
    """Return the envelope if it is genuine, current, and from Lakio's topic; else raise."""
    if not isinstance(envelope, dict) or not all(
        isinstance(envelope.get(field), str)
        for field in ("Type", "MessageId", "TopicArn", "Timestamp", "Message", "Signature")
    ):
        raise RejectedReport("MALFORMED", status=400)
    kind = envelope["Type"]
    if kind not in _SIGNED_FIELDS:
        raise RejectedReport("UNKNOWN_TYPE", status=400)

    if envelope["TopicArn"] not in settings.AWS_SNS_TOPIC_ARNS:
        raise RejectedReport("UNTRUSTED_TOPIC")

    published_at = _parse_time(envelope["Timestamp"])
    now = now or timezone.now()
    if published_at < now - MAX_AGE or published_at > now + MAX_CLOCK_SKEW:
        raise RejectedReport("STALE")

    cert_url = envelope.get("SigningCertURL")
    if not isinstance(cert_url, str) or not is_amazon_sns_url(cert_url):
        raise RejectedReport("UNTRUSTED_CERTIFICATE")
    if not cert_url.endswith(".pem"):
        raise RejectedReport("UNTRUSTED_CERTIFICATE")

    algorithm = _HASHES.get(str(envelope.get("SignatureVersion", "")))
    if algorithm is None:
        raise RejectedReport("BAD_SIGNATURE")
    try:
        signature = base64.b64decode(envelope["Signature"], validate=True)
    except (binascii.Error, ValueError) as exc:
        raise RejectedReport("BAD_SIGNATURE") from exc
    public_key = _certificate(cert_url).public_key()
    if not isinstance(public_key, rsa.RSAPublicKey):
        raise RejectedReport("BAD_SIGNATURE")
    try:
        public_key.verify(
            signature, _string_to_sign(envelope, kind), padding.PKCS1v15(), algorithm()
        )
    except InvalidSignature as exc:
        raise RejectedReport("BAD_SIGNATURE") from exc

    subscribe_url = envelope.get("SubscribeURL", "")
    return VerifiedEnvelope(
        type=kind,
        message_id=envelope["MessageId"],
        topic_arn=envelope["TopicArn"],
        published_at=published_at,
        message=envelope["Message"],
        subscribe_url=subscribe_url if isinstance(subscribe_url, str) else "",
    )


def _string_to_sign(envelope: dict[str, Any], kind: str) -> bytes:
    lines: list[str] = []
    for field in _SIGNED_FIELDS[kind]:
        value = envelope.get(field)
        if value is None:
            if field == "Subject":
                continue  # optional on notifications
            raise RejectedReport("MALFORMED", status=400)
        lines.extend((field, str(value)))
    return ("\n".join(lines) + "\n").encode("utf-8")


def _parse_time(value: str) -> datetime:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise RejectedReport("MALFORMED", status=400) from exc
    if parsed.tzinfo is None:
        raise RejectedReport("MALFORMED", status=400)
    return parsed


def _certificate(url: str) -> x509.Certificate:
    cache_key = f"sns-cert:{url}"
    pem = cache.get(cache_key)
    if not isinstance(pem, bytes):
        pem = fetch_from_amazon(url)
        cache.set(cache_key, pem, CERT_CACHE_SECONDS)
    try:
        return x509.load_pem_x509_certificate(pem)
    except ValueError as exc:
        raise RejectedReport("UNTRUSTED_CERTIFICATE") from exc


class _NoRedirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args: Any, **kwargs: Any) -> None:
        return None  # a redirect could lead away from Amazon's host


def fetch_from_amazon(url: str) -> bytes:
    """GET an Amazon SNS URL (certificate or subscription link); never follows redirects."""
    if not is_amazon_sns_url(url):
        raise RejectedReport("UNTRUSTED_CERTIFICATE")
    opener = urllib.request.build_opener(_NoRedirects)
    try:
        with opener.open(url, timeout=FETCH_TIMEOUT_SECONDS) as response:
            body: bytes = response.read(MAX_CERT_BYTES + 1)
    except OSError as exc:
        # Amazon unreachable: answer 5xx so SNS delivers the report again later.
        raise RejectedReport("AMAZON_UNREACHABLE", status=503) from exc
    if len(body) > MAX_CERT_BYTES:
        raise RejectedReport("UNTRUSTED_CERTIFICATE")
    return body
