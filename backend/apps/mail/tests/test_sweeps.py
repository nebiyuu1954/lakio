"""Maintenance sweeps (ADR-0025, docs/features/mail/sweeps.md)."""

from __future__ import annotations

import uuid
from collections.abc import Callable, Iterator
from datetime import timedelta
from typing import Any
from unittest import mock

import pytest
from django.conf import settings
from django.utils import timezone
from rest_framework.test import APIClient

from apps.mail.features.sending import status
from apps.mail.features.sweeps import services, tasks
from apps.mail.models import IdempotencyKey, Message, MessageEvent, SesReport

pytestmark = pytest.mark.django_db

Status = Message.Status


@pytest.fixture
def workspace(make_workspace: Callable[..., Any]) -> Any:
    return make_workspace()


@pytest.fixture
def queues() -> Iterator[dict[str, mock.MagicMock]]:
    """Stand-ins for the two job queues and the quota release, as the sweeps see them."""
    with (
        mock.patch.object(services, "enqueue_send") as send,
        mock.patch.object(services, "enqueue_report") as report,
        mock.patch.object(services, "release_send_quota") as release,
    ):
        yield {"send": send, "report": report, "release": release}


def _message(
    workspace: Any, *, status: str = Status.SENT, age: timedelta = timedelta(0)
) -> Message:
    message: Message = Message.objects.create(
        workspace=workspace,
        from_email="otp@addispay.et",
        to=["abebe@example.com"],
        subject="Your code",
        html="<p>Your code is 482913</p>",
        text="Your code is 482913",
        status=status,
    )
    when = timezone.now() - age
    Message.objects.filter(pk=message.pk).update(created_at=when, updated_at=when)
    message.refresh_from_db()
    return message


def _report(*, age: timedelta, processed: bool = False) -> SesReport:
    report: SesReport = SesReport.objects.create(
        sns_message_id=str(uuid.uuid4()),
        topic_arn="arn:aws:sns:eu-west-1:123456789012:lakio-ses",
        payload={"eventType": "Delivery"},
        published_at=timezone.now() - age,
        processed_at=timezone.now() if processed else None,
        outcome=SesReport.Outcome.APPLIED if processed else SesReport.Outcome.PENDING,
    )
    SesReport.objects.filter(pk=report.pk).update(received_at=timezone.now() - age)
    return report


# --- Stuck in `queued` -------------------------------------------------------------


def test_queued_too_long_is_queued_again_once_per_minute(
    workspace: Any, queues: dict[str, mock.MagicMock]
) -> None:
    stuck = _message(workspace, status=Status.QUEUED, age=timedelta(minutes=2))
    _message(workspace, status=Status.QUEUED, age=timedelta(seconds=20))  # still fresh
    _message(workspace, status=Status.SENDING, age=timedelta(minutes=2))
    _message(workspace, status=Status.SENT, age=timedelta(minutes=2))

    assert services.requeue_stuck_queued() == 1
    sent_to_queue = queues["send"].call_args.args[0]
    assert (sent_to_queue.id, sent_to_queue.workspace_id) == (stuck.id, workspace.id)
    # Running again straight away does not pile up more jobs for the same message.
    assert services.requeue_stuck_queued() == 0
    # Two minutes later both queued messages are stuck, and each is queued again.
    later = timezone.now() + timedelta(minutes=2)
    assert services.requeue_stuck_queued(now=later) == 2


def test_each_stuck_message_is_queued_with_its_own_workspace(
    workspace: Any, make_workspace: Callable[..., Any], queues: dict[str, mock.MagicMock]
) -> None:
    other = make_workspace(sending_domain=None)
    _message(workspace, status=Status.QUEUED, age=timedelta(minutes=5))
    _message(other, status=Status.QUEUED, age=timedelta(minutes=5))

    assert services.requeue_stuck_queued() == 2
    queued_for = {(c.args[0].workspace_id) for c in queues["send"].call_args_list}
    assert queued_for == {workspace.id, other.id}


def test_requeue_is_capped_per_run(workspace: Any, queues: dict[str, mock.MagicMock]) -> None:
    for _ in range(3):
        _message(workspace, status=Status.QUEUED, age=timedelta(minutes=5))

    with mock.patch.object(services, "MAX_PER_RUN", 2):
        assert services.requeue_stuck_queued() == 2
        assert services.requeue_stuck_queued() == 1


# --- Stuck in `sending` ------------------------------------------------------------


def test_sending_too_long_becomes_failed_with_unknown_outcome_and_is_never_resent(
    workspace: Any, queues: dict[str, mock.MagicMock]
) -> None:
    stuck = _message(workspace, status=Status.SENDING, age=timedelta(minutes=11))
    fresh = _message(workspace, status=Status.SENDING, age=timedelta(minutes=3))

    assert services.fail_stuck_sending() == 1

    stuck.refresh_from_db()
    fresh.refresh_from_db()
    assert stuck.status == Status.FAILED
    assert stuck.error_code == "SEND_OUTCOME_UNKNOWN"
    assert fresh.status == Status.SENDING
    queues["release"].assert_called_once_with(workspace_id=workspace.id, message_id=stuck.id)
    queues["send"].assert_not_called()
    assert services.fail_stuck_sending() == 0


def test_amazon_can_still_report_delivery_after_the_outcome_was_unknown(
    workspace: Any, queues: dict[str, mock.MagicMock]
) -> None:
    stuck = _message(workspace, status=Status.SENDING, age=timedelta(minutes=30))
    services.fail_stuck_sending()

    assert status.move(workspace_id=workspace.id, message_id=stuck.id, to=Status.DELIVERED)
    stuck.refresh_from_db()
    assert stuck.status == Status.DELIVERED


# --- Unprocessed Amazon reports ----------------------------------------------------


def test_reports_whose_job_never_ran_are_queued_again(
    queues: dict[str, mock.MagicMock],
) -> None:
    lost = _report(age=timedelta(minutes=5))
    _report(age=timedelta(seconds=30))  # its job may still be on the way
    _report(age=timedelta(minutes=5), processed=True)
    _report(age=timedelta(days=2))  # failing for over a day: left for a person

    assert services.requeue_unprocessed_reports() == 1
    queues["report"].assert_called_once_with(lost.id)


# --- Expired retry keys ------------------------------------------------------------


def test_expired_idempotency_keys_are_deleted(workspace: Any) -> None:
    now = timezone.now()
    for key, expires in (("old", now - timedelta(minutes=1)), ("live", now + timedelta(hours=1))):
        IdempotencyKey.objects.create(
            workspace=workspace, key=key, request_fingerprint="0" * 64, expires_at=expires
        )

    assert services.delete_expired_idempotency_keys() == 1
    assert list(IdempotencyKey.objects.values_list("key", flat=True)) == ["live"]


# --- Retention ---------------------------------------------------------------------


def test_bodies_older_than_90_days_are_erased_but_the_record_and_timeline_stay(
    workspace: Any,
) -> None:
    old = _message(workspace, status=Status.DELIVERED, age=timedelta(days=91))
    recent = _message(workspace, status=Status.DELIVERED, age=timedelta(days=89))
    MessageEvent.objects.create(
        workspace=workspace,
        message=old,
        kind=MessageEvent.Kind.DELIVERED,
        recipient="abebe@example.com",
        occurred_at=timezone.now() - timedelta(days=91),
    )

    assert services.erase_old_bodies() == 1

    old.refresh_from_db()
    recent.refresh_from_db()
    assert (old.html, old.text) == ("", "")
    assert old.body_erased_at is not None
    assert old.subject == "Your code" and old.status == Status.DELIVERED
    assert old.events.count() == 1
    assert recent.text == "Your code is 482913" and recent.body_erased_at is None
    # A second run finds nothing more to do.
    assert services.erase_old_bodies() == 0


def test_erasing_works_through_many_rows_in_small_batches(workspace: Any) -> None:
    for _ in range(5):
        _message(workspace, age=timedelta(days=100))

    with mock.patch.object(services, "BATCH_SIZE", 2):
        assert services.erase_old_bodies() == 5
    assert not Message.objects.filter(body_erased_at__isnull=True).exists()


def test_records_are_kept_forever(workspace: Any) -> None:
    _message(workspace, age=timedelta(days=2000))

    tasks.sweep_retention()

    assert Message.objects.count() == 1


def test_raw_amazon_reports_older_than_30_days_are_deleted_and_the_timeline_stays(
    workspace: Any,
) -> None:
    message = _message(workspace)
    old = _report(age=timedelta(days=31), processed=True)
    kept = _report(age=timedelta(days=29), processed=True)
    MessageEvent.objects.create(
        workspace=workspace,
        message=message,
        report=old,
        kind=MessageEvent.Kind.DELIVERED,
        recipient="abebe@example.com",
        occurred_at=timezone.now() - timedelta(days=31),
    )

    assert services.delete_old_reports() == 1

    assert list(SesReport.objects.values_list("id", flat=True)) == [kept.id]
    event = MessageEvent.objects.get()
    assert event.report_id is None and event.message_id == message.id


def test_the_logs_page_says_when_content_was_erased(
    workspace: Any, make_member: Callable[..., Any]
) -> None:
    message = _message(workspace, age=timedelta(days=95))
    services.erase_old_bodies()
    client = APIClient()
    client.force_login(make_member(workspace, role="DEVELOPER"))

    body = client.get(f"/api/workspaces/{workspace.id}/messages/{message.id}").json()

    assert body["body_erased_at"] is not None
    assert (body["html"], body["text"]) == ("", "")


def test_a_message_still_needs_a_body_unless_it_was_erased(workspace: Any) -> None:
    from django.db import IntegrityError, transaction

    message = _message(workspace)
    with pytest.raises(IntegrityError), transaction.atomic():
        Message.objects.filter(pk=message.pk).update(html="", text="")


# --- Schedule ----------------------------------------------------------------------


def test_every_sweep_is_on_the_timer_and_runs_on_the_maintenance_queue() -> None:
    scheduled = {entry["task"] for entry in settings.CELERY_BEAT_SCHEDULE.values()}
    for name in (
        tasks.REQUEUE_STUCK_QUEUED_TASK,
        tasks.FAIL_STUCK_SENDING_TASK,
        tasks.REQUEUE_REPORTS_TASK,
        tasks.DELETE_IDEMPOTENCY_KEYS_TASK,
        tasks.APPLY_RETENTION_TASK,
    ):
        assert name in scheduled
        assert name not in settings.CELERY_TASK_ROUTES  # so it uses the default queue
    assert settings.CELERY_TASK_DEFAULT_QUEUE == "maintenance"
