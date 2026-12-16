"""The delivery worker (docs/features/mail/delivery-worker.md)."""

from __future__ import annotations

import logging
import uuid

from celery import shared_task
from django.utils import timezone

from apps.accounts.facade import get_workspace_state
from apps.billing.facade import commit_send_quota, release_send_quota
from apps.mail.features.domains.services import domain_may_send
from apps.mail.features.sending import delivery, rate_limit, status
from apps.mail.features.sending.services import SEND_QUEUE
from apps.mail.features.suppressions.services import suppressed_among
from apps.mail.models import Message

logger = logging.getLogger(__name__)

SEND_MESSAGE_TASK = "mail.send_message"
# Waits before the 2nd, 3rd, and 4th try when Amazon is busy (EM-7, ADR-0026): about
# 2.5 minutes in all, so a login code still arrives while it is useful.
RETRY_DELAYS_SECONDS = (5, 30, 120)


def _fail(message: Message, *, code: str, reason: str) -> None:
    """Move a claimed message to `failed` and give its quota back."""
    updated = status.move(
        workspace_id=message.workspace_id,
        message_id=message.id,
        to=Message.Status.FAILED,
        error_code=code,
        error_message=reason,
    )
    if updated:
        release_send_quota(workspace_id=message.workspace_id, message_id=message.id)
    logger.warning(
        "Message failed [workspace=%s message=%s code=%s]",
        message.workspace_id,
        message.id,
        code,
    )


def _claim(ws_id: uuid.UUID, msg_id: uuid.UUID, attempt: int) -> bool:
    """Take this message for one try; only one job can win each try.

    The first try moves it `queued` -> `sending` (ADR-0006). A retry finds it still in
    `sending` and takes it only if `send_attempts` is the count it was scheduled after.
    """
    if attempt == 0:
        return status.move(
            workspace_id=ws_id, message_id=msg_id, to=Message.Status.SENDING, send_attempts=1
        )
    return bool(
        Message.objects.for_workspace(ws_id)
        .filter(pk=msg_id, status=Message.Status.SENDING, send_attempts=attempt)
        .update(send_attempts=attempt + 1, updated_at=timezone.now())
    )


def _retry_or_fail(message: Message, error: delivery.DeliveryError) -> None:
    """Schedule the next try after a wait, or give up after the last one."""
    tries = message.send_attempts
    if tries > len(RETRY_DELAYS_SECONDS):
        _fail(
            message,
            code=error.code,
            reason=f"Gave up after {tries} tries: {error.reason}",
        )
        return
    send_message.apply_async(
        args=[str(message.workspace_id), str(message.id)],
        kwargs={"attempt": tries},
        countdown=RETRY_DELAYS_SECONDS[tries - 1],
        queue=SEND_QUEUE,
    )
    logger.warning(
        "Send will be retried [workspace=%s message=%s try=%s code=%s]",
        message.workspace_id,
        message.id,
        tries,
        error.code,
    )


@shared_task(name=SEND_MESSAGE_TASK)  # type: ignore[untyped-decorator]
def send_message(workspace_id: str, message_id: str, attempt: int = 0) -> None:
    """Claim one message for one try, re-check that it may send, and send it."""
    ws_id = uuid.UUID(workspace_id)
    msg_id = uuid.UUID(message_id)
    scoped = Message.objects.for_workspace(ws_id)

    if not _claim(ws_id, msg_id, attempt):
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

    if suppressed_among(workspace_id=ws_id, addresses=message.to):
        # Blocked after the request was accepted (a bounce or complaint arrived meanwhile).
        _fail(
            message,
            code="RECIPIENT_SUPPRESSED",
            reason="A recipient is on the workspace's suppression list.",
        )
        return

    # One speed limit for all workers, counted per recipient as Amazon counts (WK-2).
    if not rate_limit.acquire(len(message.to)):
        _retry_or_fail(
            message,
            delivery.DeliveryError(
                "RATE_LIMITED",
                "Lakio's shared sending speed limit stayed full.",
                delivery.DeliveryError.RETRY,
            ),
        )
        return

    try:
        result = delivery.deliver(message)
    except delivery.DeliveryError as exc:
        if exc.outcome == delivery.DeliveryError.RETRY:
            _retry_or_fail(message, exc)
        elif exc.outcome == delivery.DeliveryError.UNKNOWN:
            _fail(
                message,
                code=delivery.SEND_OUTCOME_UNKNOWN,
                reason=(
                    "The connection dropped after the email may have reached Amazon. "
                    "It was not sent again, so it cannot arrive twice."
                ),
            )
        else:
            _fail(message, code=exc.code, reason=exc.reason)
        return

    status.move(
        workspace_id=ws_id,
        message_id=msg_id,
        to=Message.Status.SENT,
        ses_message_id=result.provider_message_id,
        sent_at=timezone.now(),
    )
    commit_send_quota(workspace_id=ws_id, message_id=msg_id)
    logger.info("Message sent [workspace=%s message=%s]", ws_id, msg_id)
