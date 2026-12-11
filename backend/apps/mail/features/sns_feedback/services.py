"""Save verified SES reports and apply them to messages (ADR-0022, ses-feedback.md)."""

from __future__ import annotations

import json
import logging
import uuid
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from django.db import transaction
from django.utils import timezone

from apps.mail.features.sending import status
from apps.mail.features.sending.delivery import SES_MESSAGE_TAG
from apps.mail.features.sns_feedback.verification import RejectedReport, VerifiedEnvelope
from apps.mail.features.suppressions.services import record_from_feedback
from apps.mail.models import Message, MessageEvent, SesReport, Suppression

logger = logging.getLogger(__name__)

FEEDBACK_QUEUE = "feedback"
SIMULATOR_DOMAIN = "simulator.amazonses.com"
Kind = MessageEvent.Kind
Outcome = SesReport.Outcome
_SUPPRESSION_REASON: dict[str, str] = {
    Kind.BOUNCED: Suppression.Reason.BOUNCE,
    Kind.COMPLAINED: Suppression.Reason.COMPLAINT,
}


def receive(envelope: VerifiedEnvelope) -> bool:
    """Save a verified notification once and queue it; return False for a repeat."""
    try:
        payload = json.loads(envelope.message)
    except ValueError as exc:
        raise RejectedReport("MALFORMED", status=400) from exc
    if not isinstance(payload, dict):
        raise RejectedReport("MALFORMED", status=400)

    with transaction.atomic():
        report, created = SesReport.objects.get_or_create(
            sns_message_id=envelope.message_id,
            defaults={
                "topic_arn": envelope.topic_arn,
                "payload": payload,
                "published_at": envelope.published_at,
            },
        )
        if created:
            transaction.on_commit(lambda: enqueue_report(report.id))
    return created


def enqueue_report(report_id: uuid.UUID) -> None:
    """Put the report's job on the `feedback` queue."""
    from apps.mail.features.sns_feedback.tasks import process_ses_report

    process_ses_report.apply_async(args=[str(report_id)], queue=FEEDBACK_QUEUE)


@dataclass(frozen=True)
class _Plan:
    kind: str
    occurred_at: datetime
    recipients: list[tuple[str, dict[str, Any]]]
    # The status the message moves to, or None (soft bounce: timeline only).
    move_to: str | None


def apply_report(report_id: uuid.UUID) -> None:
    """Apply one saved report exactly once: timeline events, then the status move."""
    with transaction.atomic():
        report = SesReport.objects.select_for_update().filter(pk=report_id).first()
        if report is None or report.processed_at is not None:
            return
        report.outcome = _apply(report)
        report.processed_at = timezone.now()
        report.save(update_fields=["outcome", "processed_at"])
    logger.info("SES report processed [report=%s outcome=%s]", report.id, report.outcome)


def _apply(report: SesReport) -> str:
    payload = report.payload if isinstance(report.payload, dict) else {}
    mail = payload.get("mail")
    mail = mail if isinstance(mail, dict) else {}
    plan = _plan(payload, default_time=report.published_at)
    if plan is None:
        return Outcome.IGNORED

    message = _find_message(mail)
    if message is None:
        logger.warning("SES report matches no message [report=%s]", report.id)
        return Outcome.NO_MESSAGE

    # From here on every write is scoped to the message's own workspace.
    addressed = {address.lower() for address in message.to}
    events = [
        MessageEvent(
            workspace_id=message.workspace_id,
            message_id=message.id,
            report=report,
            kind=plan.kind,
            recipient=recipient,
            detail=detail,
            simulated=recipient.rpartition("@")[2] == SIMULATOR_DOMAIN,
            occurred_at=plan.occurred_at,
        )
        for recipient, detail in plan.recipients
        if recipient in addressed
    ]
    if not events:
        logger.warning("SES report names no recipient of the message [report=%s]", report.id)
        return Outcome.IGNORED
    MessageEvent.objects.bulk_create(events, ignore_conflicts=True)

    ses_message_id = str(mail.get("messageId") or "")
    if ses_message_id and not message.ses_message_id:
        # The worker stopped before recording it; Amazon's report fills it in.
        Message.objects.for_workspace(message.workspace_id).filter(
            pk=message.id, ses_message_id=""
        ).update(ses_message_id=ses_message_id)
    if plan.move_to is not None:
        status.move(workspace_id=message.workspace_id, message_id=message.id, to=plan.move_to)
    reason = _SUPPRESSION_REASON.get(plan.kind)
    if reason is not None:
        # Hard bounces and complaints block the address for this workspace (ADR-0023).
        for event in events:
            record_from_feedback(
                workspace_id=message.workspace_id,
                email=event.recipient,
                reason=reason,
                message_id=message.id,
                detail=event.detail,
            )
    return Outcome.APPLIED


def _plan(payload: dict[str, Any], *, default_time: datetime) -> _Plan | None:
    event = payload.get("eventType") or payload.get("notificationType")
    if event == "Delivery":
        body = _dict(payload.get("delivery"))
        recipients: list[tuple[str, dict[str, Any]]] = [
            (_address(r), {}) for r in _list(body.get("recipients"))
        ]
        return _Plan(
            Kind.DELIVERED, _time(body, default_time), recipients, Message.Status.DELIVERED
        )

    if event == "Bounce":
        body = _dict(payload.get("bounce"))
        bounce_type = str(body.get("bounceType") or "")
        shared = {
            "bounce_type": bounce_type,
            "bounce_sub_type": str(body.get("bounceSubType") or ""),
        }
        recipients = [
            (
                _address(_dict(r).get("emailAddress")),
                {**shared, "diagnostic_code": str(_dict(r).get("diagnosticCode") or "")[:1000]},
            )
            for r in _list(body.get("bouncedRecipients"))
        ]
        if bounce_type == "Transient":
            # Mailbox full, out of office: may work tomorrow, so timeline only.
            return _Plan(Kind.SOFT_BOUNCED, _time(body, default_time), recipients, None)
        # Permanent, Undetermined, or unknown: treated as a real bounce, to be safe.
        return _Plan(Kind.BOUNCED, _time(body, default_time), recipients, Message.Status.BOUNCED)

    if event == "Complaint":
        body = _dict(payload.get("complaint"))
        detail = {
            "feedback_type": str(body.get("complaintFeedbackType") or ""),
            "sub_type": str(body.get("complaintSubType") or ""),
        }
        recipients = [
            (_address(_dict(r).get("emailAddress")), detail)
            for r in _list(body.get("complainedRecipients"))
        ]
        return _Plan(
            Kind.COMPLAINED, _time(body, default_time), recipients, Message.Status.COMPLAINED
        )

    return None  # Send, Open, Click, DeliveryDelay, ...: not used in v1


def _find_message(mail: dict[str, Any]) -> Message | None:
    """Find Lakio's message for a report, by our tag first, then Amazon's message id.

    The one lookup not scoped to a workspace: the report names a message, not a
    workspace. The workspace is taken from Lakio's own row, never from the report.
    """
    ses_message_id = str(mail.get("messageId") or "")
    tags = _dict(mail.get("tags"))
    tag_values = _list(tags.get(SES_MESSAGE_TAG))
    if tag_values:
        try:
            message_id = uuid.UUID(str(tag_values[0]))
        except ValueError:
            return None
        message = Message.objects.filter(pk=message_id).first()
        if (
            message is not None
            and message.ses_message_id
            and ses_message_id
            and message.ses_message_id != ses_message_id
        ):
            return None  # the tag and Amazon's id disagree: trust neither
        return message
    if ses_message_id:
        return Message.objects.filter(ses_message_id=ses_message_id).first()
    return None


def _dict(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _list(value: Any) -> list[Any]:
    return value if isinstance(value, list) else []


def _address(value: Any) -> str:
    """The bare address, lower-case; SES may send `Name <address>`."""
    text = str(value or "").strip()
    if "<" in text and text.endswith(">"):
        text = text.rpartition("<")[2][:-1]
    return text.lower()


def _time(body: dict[str, Any], default: datetime) -> datetime:
    try:
        parsed = datetime.fromisoformat(str(body.get("timestamp")).replace("Z", "+00:00"))
    except ValueError:
        return default
    return parsed if parsed.tzinfo is not None else default
