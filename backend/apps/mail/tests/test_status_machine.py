"""The message status machine (ADR-0021, docs/features/mail/send-email.md#state-changes)."""

from __future__ import annotations

import threading
from collections.abc import Callable
from typing import Any
from unittest import mock

import pytest
from django.db import connection

from apps.mail.features.sending import delivery, status, tasks
from apps.mail.models import Message

S = Message.Status
ALL = [s.value for s in S]

# The rules written out by hand, so the test does not just repeat the code's table.
# (from, to) pairs that are allowed; every other pair must be refused.
EXPECTED_ALLOWED = {
    ("queued", "sending"),
    ("queued", "failed"),
    ("sending", "sent"),
    ("sending", "failed"),
    # Amazon's outcomes may follow anything handed over (or maybe handed over) ...
    *{
        (f, o)
        for f in ("sending", "sent", "failed")
        for o in ("delivered", "bounced", "complained")
    },
    # ... and replace a weaker outcome, never a stronger or equal one.
    ("delivered", "bounced"),
    ("delivered", "complained"),
    ("bounced", "complained"),
}


@pytest.mark.parametrize("current", ALL)
@pytest.mark.parametrize("target", ALL)
def test_every_move_follows_the_rules(current: str, target: str) -> None:
    assert status.may_move(current, target) is ((current, target) in EXPECTED_ALLOWED)


def test_nothing_ever_returns_to_queued() -> None:
    assert not any(status.may_move(s, S.QUEUED) for s in ALL)


@pytest.fixture
def message_in(make_workspace: Callable[..., Any]) -> Callable[..., Message]:
    def _make(current: str, workspace: Any = None) -> Message:
        message: Message = Message.objects.create(
            workspace=workspace or make_workspace(),
            from_email="otp@addispay.et",
            to=["abebe@example.com", "sara@example.com"],
            subject="Your code",
            text="Your code",
            status=current,
        )
        return message

    return _make


def _move(message: Message, to: str, **fields: Any) -> bool:
    return status.move(workspace_id=message.workspace_id, message_id=message.id, to=to, **fields)


@pytest.mark.django_db
def test_allowed_move_changes_status_and_fields(message_in: Callable[..., Message]) -> None:
    message = message_in(S.SENDING)

    assert _move(message, S.SENT, ses_message_id="ses-1") is True

    message.refresh_from_db()
    assert message.status == S.SENT
    assert message.ses_message_id == "ses-1"


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("current", "late"),
    [
        (S.BOUNCED, S.SENT),  # a late "sent" never hides a bounce
        (S.BOUNCED, S.DELIVERED),
        (S.COMPLAINED, S.DELIVERED),
        (S.COMPLAINED, S.BOUNCED),
        (S.DELIVERED, S.DELIVERED),  # a repeated report changes nothing
        (S.SENT, S.SENDING),
        (S.FAILED, S.SENDING),
        (S.QUEUED, S.DELIVERED),  # never handed to Amazon
    ],
)
def test_backward_or_repeated_move_is_ignored(
    message_in: Callable[..., Message], current: str, late: str
) -> None:
    message = message_in(current)

    assert _move(message, late, error_code="SHOULD_NOT_BE_WRITTEN") is False

    message.refresh_from_db()
    assert message.status == current
    assert message.error_code == ""


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("reports", "final"),
    [
        ([S.DELIVERED, S.BOUNCED, S.DELIVERED], S.BOUNCED),
        ([S.COMPLAINED, S.DELIVERED, S.BOUNCED], S.COMPLAINED),
        ([S.DELIVERED, S.DELIVERED], S.DELIVERED),
        ([S.BOUNCED, S.COMPLAINED], S.COMPLAINED),
    ],
)
def test_most_serious_outcome_wins_in_any_order(
    message_in: Callable[..., Message], reports: list[str], final: str
) -> None:
    message = message_in(S.SENT)

    for report in reports:
        _move(message, report)

    message.refresh_from_db()
    assert message.status == final


@pytest.mark.django_db
def test_amazon_report_overrides_failed(message_in: Callable[..., Message]) -> None:
    message = message_in(S.FAILED)

    assert _move(message, S.DELIVERED) is True

    message.refresh_from_db()
    assert message.status == S.DELIVERED


@pytest.mark.django_db
def test_move_from_another_workspace_changes_nothing(
    message_in: Callable[..., Message], make_workspace: Callable[..., Any]
) -> None:
    message = message_in(S.SENT)
    other = make_workspace(sending_domain=None)

    moved = status.move(workspace_id=other.id, message_id=message.id, to=S.BOUNCED)

    assert moved is False
    message.refresh_from_db()
    assert message.status == S.SENT


def test_unknown_target_is_a_programming_error() -> None:
    with pytest.raises(ValueError, match="Unknown target status"):
        status.move(workspace_id=mock.sentinel.ws, message_id=mock.sentinel.msg, to="opened")


@pytest.mark.django_db
def test_worker_does_not_overwrite_an_earlier_amazon_report(
    message_in: Callable[..., Message], monkeypatch: pytest.MonkeyPatch
) -> None:
    message = message_in(S.QUEUED)
    monkeypatch.setattr(tasks, "domain_may_send", lambda **_: True)

    def deliver_and_report_bounce(msg: Message) -> delivery.DeliveryResult:
        # Amazon's bounce report lands before the worker records "sent".
        _move(msg, S.BOUNCED)
        return delivery.DeliveryResult(provider_message_id="ses-1")

    monkeypatch.setattr(delivery, "deliver", deliver_and_report_bounce)
    with mock.patch.object(tasks, "commit_send_quota") as commit:
        tasks.send_message(str(message.workspace_id), str(message.id))

    message.refresh_from_db()
    assert message.status == S.BOUNCED
    commit.assert_called_once()  # Amazon took it, so the send still counts


@pytest.mark.django_db(transaction=True)
def test_two_moves_at_once_only_one_wins(message_in: Callable[..., Message]) -> None:
    message = message_in(S.SENDING)
    start = threading.Barrier(2)
    results: dict[str, bool] = {}

    def attempt(target: str) -> None:
        try:
            start.wait(5)
            results[target] = _move(message, target)
        finally:
            connection.close()

    threads = [threading.Thread(target=attempt, args=(t,)) for t in (S.SENT, S.FAILED)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(10)

    assert sorted(results.values()) == [False, True]
    message.refresh_from_db()
    winner = next(t for t, won in results.items() if won)
    assert message.status == winner
