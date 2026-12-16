"""Send rules and the save step for `POST /v1/emails` (docs/features/mail/send-email.md)."""

from __future__ import annotations

import logging
import uuid
from collections.abc import Sequence
from typing import Any

from django.db import transaction
from rest_framework import status as http_status

from apps.accounts.facade import SENDING_SCOPES, ApiKeyPrincipalDTO
from apps.billing.facade import reserve_send_quota
from apps.mail.features.domains.services import domain_may_send
from apps.mail.features.suppressions.services import (
    RecipientSuppressedError,
    ensure_not_suppressed,
    suppressed_among,
)
from apps.mail.models import Attachment, Message
from core import storage
from core.exceptions import DomainError

logger = logging.getLogger(__name__)

SEND_QUEUE = "send"
# The body limit is 1 MB of `html` plus `text`, checked after parsing. JSON escaping can
# double non-Latin text (one Amharic letter is 3 bytes in UTF-8, 6 as a JSON escape), so
# the raw request may be larger than the content it carries.
# Attachments add up to 10 MB of files, sent as base64 (a third larger): with the body,
# a single send may be up to 18 MB (EM-6).
MAX_REQUEST_BYTES = 18 * 1024 * 1024
# A batch holds up to 100 emails, each within the single-send limits, and the whole
# request is refused before it is read if it is over 10 MB (EM-10).
MAX_BATCH_EMAILS = 100
MAX_BATCH_REQUEST_BYTES = 10 * 1024 * 1024


class StorageUnavailableError(DomainError):
    default_code = "STORAGE_UNAVAILABLE"
    default_message = "Attachments could not be stored just now; nothing was sent. Try again."
    status_code = http_status.HTTP_503_SERVICE_UNAVAILABLE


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


def ensure_request_size(content_length: str | None, *, limit: int = MAX_REQUEST_BYTES) -> None:
    """Refuse a send whose declared size is over `limit` bytes, before parsing it."""
    try:
        size = int(content_length or 0)
    except ValueError:
        size = 0
    if size > limit:
        raise RequestTooLargeError(details={"max_bytes": limit})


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


def _sender_domain(data: dict[str, Any]) -> str:
    _, from_email = data["from"]
    return str(from_email).rsplit("@", 1)[1].lower()


def attachment_key(*, workspace_id: uuid.UUID, message_id: uuid.UUID, position: int) -> str:
    """Where one attachment's bytes live in storage: grouped by workspace and email."""
    return f"attachments/{workspace_id}/{message_id}/{position}"


def _upload_attachments(
    principal: ApiKeyPrincipalDTO, message_id: uuid.UUID, files: Sequence[dict[str, Any]]
) -> list[str]:
    """Store each file before the email is saved; on failure delete what was stored."""
    keys: list[str] = []
    try:
        for position, item in enumerate(files):
            key = attachment_key(
                workspace_id=principal.workspace_id, message_id=message_id, position=position
            )
            storage.put_object(key=key, data=item["content"], content_type=item["content_type"])
            keys.append(key)
    except storage.StorageError as exc:
        _discard(keys)
        raise StorageUnavailableError() from exc
    return keys


def _discard(keys: Sequence[str]) -> None:
    """Best-effort delete of files whose email was never saved."""
    try:
        storage.delete_objects(keys)
    except storage.StorageError:
        logger.warning("Could not delete %s unused attachment file(s)", len(keys))


def _save(
    principal: ApiKeyPrincipalDTO,
    data: dict[str, Any],
    *,
    message_id: uuid.UUID | None = None,
    attachment_keys: Sequence[str] = (),
) -> Message:
    """Save one email as `queued`, reserve its quota, and queue its job after commit.

    Call inside a transaction: a failed save, here or for any other email in the same
    request, rolls everything back and queues nothing.
    """
    from_name, from_email = data["from"]
    message: Message = Message.objects.create(
        id=message_id or uuid.uuid4(),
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
    Attachment.objects.bulk_create(
        Attachment(
            workspace_id=principal.workspace_id,
            message=message,
            position=position,
            filename=item["filename"],
            content_type=item["content_type"],
            size=len(item["content"]),
            disposition=item["disposition"],
            content_id=item.get("content_id", ""),
            storage_key=key,
        )
        for position, (item, key) in enumerate(
            zip(data.get("attachments") or [], attachment_keys, strict=True)
        )
    )
    reserve_send_quota(
        workspace_id=principal.workspace_id,
        message_id=message.id,
        units=len(message.to),
    )
    # Queue the job only once the save is committed, so a failed save never sends.
    transaction.on_commit(lambda: enqueue_send(message))
    return message


def create_message(*, principal: ApiKeyPrincipalDTO, data: dict[str, Any]) -> Message:
    """Save one accepted send as a `queued` message."""
    if not domain_may_send(workspace_id=principal.workspace_id, domain=_sender_domain(data)):
        raise DomainNotVerifiedError()
    ensure_not_suppressed(workspace_id=principal.workspace_id, addresses=data["to"])

    message_id = uuid.uuid4()
    keys = _upload_attachments(principal, message_id, data.get("attachments") or [])
    try:
        with transaction.atomic():
            return _save(principal, data, message_id=message_id, attachment_keys=keys)
    except BaseException:
        _discard(keys)
        raise


def create_messages(
    *, principal: ApiKeyPrincipalDTO, items: Sequence[dict[str, Any]]
) -> list[Message]:
    """Save a whole batch, or nothing (EM-10).

    Every email is checked first. Any unverified sender domain or blocked recipient
    refuses the whole batch, naming each problem by its position (0-based).
    """
    allowed: dict[str, bool] = {}
    unverified: dict[str, str] = {}
    for index, data in enumerate(items):
        domain = _sender_domain(data)
        if domain not in allowed:
            allowed[domain] = domain_may_send(workspace_id=principal.workspace_id, domain=domain)
        if not allowed[domain]:
            unverified[str(index)] = domain
    if unverified:
        raise DomainNotVerifiedError(details={"emails": unverified})

    blocked = {
        s.email: s.reason
        for s in suppressed_among(
            workspace_id=principal.workspace_id,
            addresses={address for data in items for address in data["to"]},
        )
    }
    if blocked:
        raise RecipientSuppressedError(
            details={
                "suppressed": [
                    {"index": index, "email": address, "reason": blocked[address.lower()]}
                    for index, data in enumerate(items)
                    for address in data["to"]
                    if address.lower() in blocked
                ]
            }
        )

    with transaction.atomic():
        return [_save(principal, data) for data in items]


def enqueue_send(message: Message) -> None:
    """Put the message's send job on the `send` queue."""
    from apps.mail.features.sending.tasks import send_message

    send_message.apply_async(
        args=[str(message.workspace_id), str(message.id)],
        queue=SEND_QUEUE,
    )
