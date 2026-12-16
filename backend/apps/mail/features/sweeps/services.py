"""Maintenance sweeps: self-healing and retention (ADR-0025, docs/features/mail/sweeps.md).

Every sweep is safe to run twice and at the same time as another copy of itself: each
one either changes rows with a guarded update or only queues jobs that guard themselves.

Sweeps look across all workspaces, because they repair or tidy the whole system. They
never decide anything for a tenant from another tenant's data: every action is taken on
one row, with that row's own `workspace_id` (architecture rule 1).
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta
from typing import Any

from django.db.models import QuerySet
from django.utils import timezone

from apps.billing.facade import release_send_quota
from apps.mail.features.sending import status
from apps.mail.features.sending.delivery import SEND_OUTCOME_UNKNOWN
from apps.mail.features.sending.services import enqueue_send
from apps.mail.features.sns_feedback.services import enqueue_report
from apps.mail.models import Attachment, IdempotencyKey, Message, SesReport
from core import storage

logger = logging.getLogger(__name__)

# How long a message may wait in `queued` before its send job is queued again (WK-7).
QUEUED_GRACE = timedelta(minutes=1)
# How long a message may sit in `sending` before the outcome is declared unknown.
SENDING_TIMEOUT = timedelta(minutes=10)
# How long a report may wait unprocessed before its job is queued again, and how far
# back the sweep looks: a report still failing after a day is left for a person.
REPORT_GRACE = timedelta(minutes=2)
REPORT_RETRY_WINDOW = timedelta(days=1)
# Retention (ADR-0025): bodies are erased after 90 days; records are kept; raw Amazon
# reports, whose useful part is already in the timeline, are deleted after 30 days.
BODY_RETENTION = timedelta(days=90)
REPORT_RETENTION = timedelta(days=30)

# Small batches keep each statement short, so sends and the dashboard never wait on it.
BATCH_SIZE = 1000
# A cap per run, so a long outage is worked off over several runs, not in one burst.
MAX_PER_RUN = 500


def requeue_stuck_queued(*, now: datetime | None = None) -> int:
    """Queue the send job again for messages waiting in `queued` too long.

    The worker's claim (`queued` -> `sending`) makes a repeated job harmless. Each
    re-queued message gets a fresh `updated_at`, so it is queued again at most once per
    grace period while the workers are down, not on every run.
    """
    now = now or timezone.now()
    stuck = list(
        Message.objects.filter(status=Message.Status.QUEUED, updated_at__lt=now - QUEUED_GRACE)
        .order_by("created_at")
        .values_list("id", "workspace_id")[:MAX_PER_RUN]
    )
    requeued = 0
    for message_id, workspace_id in stuck:
        touched = (
            Message.objects.for_workspace(workspace_id)
            .filter(pk=message_id, status=Message.Status.QUEUED)
            .update(updated_at=now)
        )
        if not touched:
            continue  # claimed or cancelled meanwhile
        enqueue_send(Message(id=message_id, workspace_id=workspace_id))
        requeued += 1
    if requeued:
        logger.warning("Re-queued %s stuck queued message(s)", requeued)
    return requeued


def fail_stuck_sending(*, now: datetime | None = None) -> int:
    """Declare the outcome unknown for messages stuck in `sending` (a worker died mid-send).

    Never sent again: Amazon may already have it, and a login code must not arrive
    twice. If Amazon did accept it, its report later moves the message on from `failed`
    (ADR-0021). The quota reservation is released, as for any failed message.
    """
    now = now or timezone.now()
    stuck = list(
        Message.objects.filter(status=Message.Status.SENDING, updated_at__lt=now - SENDING_TIMEOUT)
        .order_by("updated_at")
        .values_list("id", "workspace_id")[:MAX_PER_RUN]
    )
    failed = 0
    for message_id, workspace_id in stuck:
        moved = status.move(
            workspace_id=workspace_id,
            message_id=message_id,
            to=Message.Status.FAILED,
            error_code=SEND_OUTCOME_UNKNOWN,
            error_message=(
                "Sending stopped before Lakio learned whether Amazon accepted the email. "
                "It was not sent again, so it cannot arrive twice."
            ),
        )
        if moved:
            release_send_quota(workspace_id=workspace_id, message_id=message_id)
            failed += 1
    if failed:
        logger.warning("Marked %s stuck sending message(s) as outcome unknown", failed)
    return failed


def requeue_unprocessed_reports(*, now: datetime | None = None) -> int:
    """Queue Amazon reports again whose job never ran (lost from Redis or crashed)."""
    now = now or timezone.now()
    report_ids = list(
        SesReport.objects.filter(
            processed_at__isnull=True,
            received_at__lt=now - REPORT_GRACE,
            received_at__gte=now - REPORT_RETRY_WINDOW,
        )
        .order_by("received_at")
        .values_list("id", flat=True)[:MAX_PER_RUN]
    )
    for report_id in report_ids:
        enqueue_report(report_id)  # applying a report is guarded and runs once
    if report_ids:
        logger.warning("Re-queued %s unprocessed Amazon report(s)", len(report_ids))
    return len(report_ids)


def delete_expired_idempotency_keys(*, now: datetime | None = None) -> int:
    """Delete `Idempotency-Key` records past their 24 hours (ADR-0020)."""
    now = now or timezone.now()
    return _delete_in_batches(IdempotencyKey.objects.filter(expires_at__lt=now))


def erase_old_bodies(*, now: datetime | None = None) -> int:
    """Erase the content of emails older than 90 days; their records and timelines stay."""
    now = now or timezone.now()
    cutoff = now - BODY_RETENTION
    total = 0
    while True:
        ids = list(
            Message.objects.filter(created_at__lt=cutoff, body_erased_at__isnull=True)
            .order_by("created_at")
            .values_list("id", flat=True)[:BATCH_SIZE]
        )
        if not ids:
            break
        total += Message.objects.filter(pk__in=ids, body_erased_at__isnull=True).update(
            html="", text="", body_erased_at=now
        )
        if len(ids) < BATCH_SIZE:
            break
    if total:
        logger.info("Erased the content of %s email(s) older than 90 days", total)
    erase_files_of_erased_messages()
    return total


def erase_files_of_erased_messages() -> int:
    """Delete the stored files of every email whose content was erased (ADR-0027).

    The file's name, type and size stay as a record. If storage cannot be reached, the
    rest waits for the next run: the rows still point at their files until deleted.
    """
    total = 0
    pending = Attachment.objects.filter(message__body_erased_at__isnull=False).exclude(
        storage_key=""
    )
    while True:
        rows = list(pending.order_by("pk").values_list("pk", "storage_key")[:BATCH_SIZE])
        if not rows:
            break
        try:
            storage.delete_objects(key for _, key in rows)
        except storage.StorageError:
            logger.warning("File storage unreachable; erased emails' files wait for the next run")
            break
        total += Attachment.objects.filter(pk__in=[pk for pk, _ in rows]).update(storage_key="")
        if len(rows) < BATCH_SIZE:
            break
    if total:
        logger.info("Deleted %s attachment file(s) of erased emails", total)
    return total


def delete_old_reports(*, now: datetime | None = None) -> int:
    """Delete raw Amazon reports older than 30 days; the timeline rows they made stay."""
    now = now or timezone.now()
    return _delete_in_batches(SesReport.objects.filter(received_at__lt=now - REPORT_RETENTION))


def _delete_in_batches(queryset: QuerySet[Any]) -> int:
    """Delete the rows `queryset` matches, a batch at a time; return how many."""
    total = 0
    while True:
        ids = list(queryset.values_list("pk", flat=True)[:BATCH_SIZE])
        if not ids:
            break
        queryset.model.objects.filter(pk__in=ids).delete()
        total += len(ids)
        if len(ids) < BATCH_SIZE:
            break
    return total
