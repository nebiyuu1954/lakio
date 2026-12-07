"""The delivery worker (docs/features/mail/delivery-worker.md)."""

from __future__ import annotations

import logging
import uuid

from celery import shared_task
from django.utils import timezone

from apps.accounts.facade import get_workspace_state
from apps.billing.facade import commit_send_quota, release_send_quota
from apps.mail.features.sending import delivery
from apps.mail.features.sending.services import domain_may_send
from apps.mail.models import Message

logger = logging.getLogger(__name__)

SEND_MESSAGE_TASK = "mail.send_message"


def _fail(message: Message, *, code: str, reason: str) -> None:
    """Move a claimed message to `failed` and give its quota back."""
    updated = (
        Message.objects.for_workspace(message.workspace_id)
        .filter(pk=message.pk, status=Message.Status.SENDING)
        .update(
            status=Message.Status.FAILED,
            error_code=code,
            error_message=reason,
            updated_at=timezone.now(),
        )
    )
    if updated:
        release_send_quota(workspace_id=message.workspace_id, message_id=message.id)
    logger.warning(
        "Message failed [workspace=%s message=%s code=%s]",
        message.workspace_id,
        message.id,
        code,
    )


@shared_task(name=SEND_MESSAGE_TASK)  # type: ignore[untyped-decorator]
def send_message(workspace_id: str, message_id: str) -> None:
    """Claim one queued message, re-check that it may send, and send it."""
    ws_id = uuid.UUID(workspace_id)
    msg_id = uuid.UUID(message_id)
    scoped = Message.objects.for_workspace(ws_id)

    # Claim: only one run can move it from `queued` to `sending` (ADR-0006).
    claimed = scoped.filter(pk=msg_id, status=Message.Status.QUEUED).update(
        status=Message.Status.SENDING, updated_at=timezone.now()
    )
    if not claimed:
        logger.info("Message not claimable, skipping [workspace=%s message=%s]", ws_id, msg_id)
        return
    message: Message = scoped.get(pk=msg_id)

    workspace = get_workspace_state(workspace_id=ws_id)
    if workspace is None or not workspace.is_active:
        _fail(
            message,
            code="WORKSPACE_NOT_ACTIVE",
            reason="The workspace cannot send live email right now.",
        )
        return

    sender_domain = message.from_email.rpartition("@")[2].lower()
    if not domain_may_send(workspace_id=ws_id, domain=sender_domain):
        _fail(
            message,
            code="DOMAIN_NOT_VERIFIED",
            reason="The sender's domain is not a verified sending domain.",
        )
        return

    try:
        result = delivery.deliver(message)
    except delivery.DeliveryError as exc:
        _fail(message, code=exc.code, reason=exc.reason)
        return

    scoped.filter(pk=msg_id, status=Message.Status.SENDING).update(
        status=Message.Status.SENT,
        ses_message_id=result.provider_message_id,
        sent_at=timezone.now(),
        updated_at=timezone.now(),
    )
    commit_send_quota(workspace_id=ws_id, message_id=msg_id)
    logger.info("Message sent [workspace=%s message=%s]", ws_id, msg_id)
