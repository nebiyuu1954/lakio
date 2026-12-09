"""Talk to Amazon SES about domain identities (create, read status, delete).

In local stand-in mode (`MAIL_TRANSPORT=mailpit`) there is no Amazon: adding a domain
returns made-up records and every check says verified. That rule never applies anywhere
else, because production refuses `mailpit` (IN-8, docs/features/mail/domains.md).
"""

from __future__ import annotations

import logging
import secrets
from dataclasses import dataclass
from typing import Any

import boto3
from botocore.exceptions import BotoCoreError, ClientError
from django.conf import settings

logger = logging.getLogger(__name__)

# Ask SES for 2048-bit Easy DKIM keys instead of relying on its default.
DKIM_KEY_LENGTH = "RSA_2048_BIT"
DKIM_TOKEN_COUNT = 3


class SesUnavailableError(Exception):
    """SES could not be reached, throttled us, or failed; the caller may retry later."""


@dataclass(frozen=True)
class DkimState:
    """SES's DKIM verdict for one domain: its raw status and its three tokens."""

    status: str
    tokens: tuple[str, ...]


def _local_stand_in() -> bool:
    return bool(settings.MAIL_TRANSPORT == "mailpit")


def ses_client() -> Any:
    """Return an SES v2 client; credentials come from the environment only."""
    return boto3.client("sesv2", region_name=settings.AWS_SES_REGION)


def _error_code(exc: ClientError) -> str:
    return str(exc.response.get("Error", {}).get("Code", ""))


def create_identity(name: str) -> tuple[str, ...]:
    """Start verifying `name` with Easy DKIM and return its three DKIM tokens.

    An identity left over in SES (a released or deleted domain) is replaced, so the
    new owner always gets fresh records. Callers hold the name's lock while calling.
    """
    if _local_stand_in():
        return tuple(secrets.token_hex(16) for _ in range(DKIM_TOKEN_COUNT))
    client = ses_client()
    try:
        try:
            response = client.create_email_identity(
                EmailIdentity=name,
                DkimSigningAttributes={"NextSigningKeyLength": DKIM_KEY_LENGTH},
            )
        except ClientError as exc:
            if _error_code(exc) != "AlreadyExistsException":
                raise
            client.delete_email_identity(EmailIdentity=name)
            response = client.create_email_identity(
                EmailIdentity=name,
                DkimSigningAttributes={"NextSigningKeyLength": DKIM_KEY_LENGTH},
            )
    except (ClientError, BotoCoreError) as exc:
        logger.warning("SES create identity failed [domain=%s error=%s]", name, exc)
        raise SesUnavailableError(str(exc)) from exc
    return tuple(response.get("DkimAttributes", {}).get("Tokens", []))


def get_dkim_state(name: str) -> DkimState:
    """Return SES's current DKIM status for `name`; an identity SES lost counts as FAILED."""
    if _local_stand_in():
        return DkimState(status="SUCCESS", tokens=())
    try:
        response = ses_client().get_email_identity(EmailIdentity=name)
    except ClientError as exc:
        if _error_code(exc) == "NotFoundException":
            return DkimState(status="FAILED", tokens=())
        logger.warning("SES get identity failed [domain=%s error=%s]", name, exc)
        raise SesUnavailableError(str(exc)) from exc
    except BotoCoreError as exc:
        raise SesUnavailableError(str(exc)) from exc
    dkim = response.get("DkimAttributes", {})
    return DkimState(
        status=str(dkim.get("Status", "NOT_STARTED")),
        tokens=tuple(dkim.get("Tokens", [])),
    )


def delete_identity(name: str) -> None:
    """Remove `name` from SES; an identity that is already gone is fine."""
    if _local_stand_in():
        return
    try:
        ses_client().delete_email_identity(EmailIdentity=name)
    except ClientError as exc:
        if _error_code(exc) == "NotFoundException":
            return
        raise SesUnavailableError(str(exc)) from exc
    except BotoCoreError as exc:
        raise SesUnavailableError(str(exc)) from exc
