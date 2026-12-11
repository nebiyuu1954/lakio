"""Send rules and the save step for `POST /v1/emails` (docs/features/mail/send-email.md)."""

from __future__ import annotations

from typing import Any

from django.db import transaction
from rest_framework import status as http_status

from apps.accounts.facade import SENDING_SCOPES, ApiKeyPrincipalDTO
from apps.billing.facade import reserve_send_quota
from apps.mail.features.domains.services import domain_may_send
from apps.mail.features.suppressions.services import ensure_not_suppressed
from apps.mail.models import Message
from core.exceptions import DomainError

SEND_QUEUE = "send"
# The body limit is 1 MB of `html` plus `text`, checked after parsing. JSON escaping can
# double non-Latin text (one Amharic letter is 3 bytes in UTF-8, 6 as a JSON escape), so
# the raw request may be larger; anything over 3 MB is refused before it is read.
MAX_REQUEST_BYTES = 3 * 1024 * 1024


class TestKeyNotSupportedYetError(DomainError):
    default_code = "TEST_KEY_NOT_SUPPORTED_YET"
    default_message = (
        "Test keys (lk_test_) cannot send yet; the Sandbox Inbox arrives later. "
        "Use an lk_live_ key."
    )
    status_code = http_status.HTTP_403_FORBIDDEN


class InsufficientScopeError(DomainError):
    default_code = "INSUFFICIENT_SCOPE"
    default_message = "This API key is not allowed to send email."
    status_code = http_status.HTTP_403_FORBIDDEN


class WorkspaceDisabledError(DomainError):
    default_code = "WORKSPACE_DISABLED"
    default_message = "Workspace is suspended or archived."
    status_code = http_status.HTTP_403_FORBIDDEN


class WorkspaceNotActiveError(DomainError):
    default_code = "WORKSPACE_NOT_ACTIVE"
    default_message = "Submit your workspace for review to send live email."
    status_code = http_status.HTTP_403_FORBIDDEN


class DomainNotVerifiedError(DomainError):
    default_code = "DOMAIN_NOT_VERIFIED"
    default_message = "The sender's domain is not a verified sending domain of this workspace."
    status_code = http_status.HTTP_403_FORBIDDEN


class RequestTooLargeError(DomainError):
    default_code = "REQUEST_TOO_LARGE"
    default_message = "The request is too large. `html` and `text` together must be at most 1 MB."
    status_code = http_status.HTTP_413_REQUEST_ENTITY_TOO_LARGE


def ensure_request_size(content_length: str | None) -> None:
    """Refuse a send whose declared size is over `MAX_REQUEST_BYTES`, before parsing it."""
    try:
        size = int(content_length or 0)
    except ValueError:
        size = 0
    if size > MAX_REQUEST_BYTES:
        raise RequestTooLargeError(details={"max_bytes": MAX_REQUEST_BYTES})


def ensure_key_may_use_v1_emails(principal: ApiKeyPrincipalDTO) -> None:
    """Refuse test keys until the Sandbox Inbox (M3)."""
    if principal.is_test:
        raise TestKeyNotSupportedYetError()


def ensure_may_send(principal: ApiKeyPrincipalDTO) -> None:
    """Check the key's scope and the workspace's lifecycle before a send is accepted."""
    ensure_key_may_use_v1_emails(principal)
    if not principal.has_any_scope(*SENDING_SCOPES):
        raise InsufficientScopeError()
    if principal.workspace_is_disabled:
        raise WorkspaceDisabledError()
    if not principal.workspace_is_active:
        raise WorkspaceNotActiveError()


def create_message(*, principal: ApiKeyPrincipalDTO, data: dict[str, Any]) -> Message:
    """Save one accepted send as a `queued` message."""
    from_name, from_email = data["from"]
    domain = from_email.rsplit("@", 1)[1].lower()
    if not domain_may_send(workspace_id=principal.workspace_id, domain=domain):
        raise DomainNotVerifiedError()
    ensure_not_suppressed(workspace_id=principal.workspace_id, addresses=data["to"])

    with transaction.atomic():
        message: Message = Message.objects.create(
            workspace_id=principal.workspace_id,
            api_key_id=principal.key_id,
            from_name=from_name,
            from_email=from_email,
            to=data["to"],
            reply_to=data.get("reply_to", ""),
            subject=data["subject"],
            html=data.get("html", ""),
            text=data.get("text", ""),
        )
        reserve_send_quota(
            workspace_id=principal.workspace_id,
            message_id=message.id,
            units=len(message.to),
        )
        # Queue the job only once the save is committed, so a failed save never sends.
        transaction.on_commit(lambda: enqueue_send(message))
    return message


def enqueue_send(message: Message) -> None:
    """Put the message's send job on the `send` queue."""
    from apps.mail.features.sending.tasks import send_message

    send_message.apply_async(
        args=[str(message.workspace_id), str(message.id)],
        queue=SEND_QUEUE,
    )
