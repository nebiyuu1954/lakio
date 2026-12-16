"""Retries when Amazon is busy, and the shared sending speed limit (ADR-0026)."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any
from unittest import mock

import pytest
from botocore.exceptions import ClientError, EndpointConnectionError, ReadTimeoutError
from django.core.cache import cache

from apps.mail.features.sending import delivery, rate_limit, tasks
from apps.mail.models import Message, Suppression

pytestmark = [pytest.mark.django_db, pytest.mark.usefixtures("domains_allow")]

Status = Message.Status


@pytest.fixture
def domains_allow(monkeypatch: pytest.MonkeyPatch) -> None:
    """Stand in for the Domains feature: treat the sender domain as verified."""
    monkeypatch.setattr(tasks, "domain_may_send", lambda **_: True)


@pytest.fixture
def queued(make_workspace: Callable[..., Any]) -> Callable[..., Message]:
    def _make(**overrides: Any) -> Message:
        fields: dict[str, Any] = {
            "workspace": make_workspace(),
            "from_email": "otp@addispay.et",
            "to": ["abebe@example.com"],
            "subject": "Your login code",
            "text": "Your code is 482913",
        }
        fields.update(overrides)
        message: Message = Message.objects.create(**fields)
        return message

    return _make


def _run(message: Message) -> Message:
    tasks.send_message(str(message.workspace_id), str(message.id))
    message.refresh_from_db()
    return message


def _client_error(code: str, message: str = "", status: int = 400) -> ClientError:
    return ClientError(
        {
            "Error": {"Code": code, "Message": message or code},
            "ResponseMetadata": {"HTTPStatusCode": status},
        },
        "SendEmail",
    )


class _Amazon:
    """A fake Amazon that answers each try from a script: an error to raise, or OK."""

    def __init__(self, *answers: Exception | None) -> None:
        self.answers = list(answers)
        self.calls = 0

    def __call__(self) -> _Amazon:  # stands in for `delivery.ses_client`
        return self

    def send_email(self, **kwargs: Any) -> Any:
        self.calls += 1
        answer = self.answers.pop(0) if self.answers else None
        if answer is not None:
            raise answer
        return {"MessageId": f"ses-{self.calls}"}


@pytest.fixture
def retries(monkeypatch: pytest.MonkeyPatch) -> list[dict[str, Any]]:
    """Run each scheduled retry at once and record how long it would have waited."""
    scheduled: list[dict[str, Any]] = []

    def _apply_async(args: list[str], kwargs: dict[str, Any], **options: Any) -> None:
        scheduled.append({"kwargs": kwargs, **options})
        tasks.send_message(*args, **kwargs)

    monkeypatch.setattr(tasks.send_message, "apply_async", _apply_async)
    return scheduled


def _amazon(monkeypatch: pytest.MonkeyPatch, *answers: Exception | None) -> _Amazon:
    fake = _Amazon(*answers)
    monkeypatch.setattr(delivery, "ses_client", fake)
    return fake


BUSY = _client_error("TooManyRequestsException", "Maximum sending rate exceeded.")


# --- Retries -----------------------------------------------------------------------


def test_busy_amazon_is_retried_and_the_email_is_sent(
    queued: Callable[..., Message],
    monkeypatch: pytest.MonkeyPatch,
    retries: list[dict[str, Any]],
) -> None:
    amazon = _amazon(monkeypatch, BUSY, None)

    message = _run(queued())

    assert message.status == Status.SENT
    assert message.ses_message_id == "ses-2"
    assert message.send_attempts == 2
    assert amazon.calls == 2
    assert [r["countdown"] for r in retries] == [5]
    assert retries[0]["queue"] == "send"


def test_busy_amazon_is_tried_four_times_over_about_2_5_minutes_then_failed(
    queued: Callable[..., Message],
    monkeypatch: pytest.MonkeyPatch,
    retries: list[dict[str, Any]],
) -> None:
    amazon = _amazon(monkeypatch, BUSY, BUSY, BUSY, BUSY)

    with mock.patch.object(tasks, "release_send_quota") as release:
        message = _run(queued())

    assert amazon.calls == 4
    assert [r["countdown"] for r in retries] == [5, 30, 120]
    assert message.status == Status.FAILED
    assert message.error_code == "TRANSPORT_ERROR"
    assert message.error_message.startswith("Gave up after 4 tries")
    release.assert_called_once()


@pytest.mark.parametrize(
    "error",
    [
        _client_error("InternalFailure", status=500),
        _client_error("SomethingNew", status=503),
        EndpointConnectionError(endpoint_url="https://email.eu-west-1.amazonaws.com"),
    ],
    ids=["internal-failure", "any-5xx", "never-connected"],
)
def test_outages_before_amazon_took_the_email_are_retried(
    queued: Callable[..., Message],
    monkeypatch: pytest.MonkeyPatch,
    retries: list[dict[str, Any]],
    error: Exception,
) -> None:
    _amazon(monkeypatch, error, None)

    message = _run(queued())

    assert message.status == Status.SENT
    assert len(retries) == 1


@pytest.mark.parametrize(
    ("error", "code"),
    [
        (_client_error("MessageRejected", "Email address is not verified."), "SES_REJECTED"),
        (_client_error("AccountSuspendedException"), "SES_REJECTED"),
        (_client_error("Throttling", "Daily message quota exceeded."), "SES_DAILY_QUOTA_EXCEEDED"),
    ],
    ids=["rejected", "account-paused", "daily-quota"],
)
def test_permanent_refusals_are_never_retried(
    queued: Callable[..., Message],
    monkeypatch: pytest.MonkeyPatch,
    retries: list[dict[str, Any]],
    error: Exception,
    code: str,
) -> None:
    amazon = _amazon(monkeypatch, error)

    message = _run(queued())

    assert amazon.calls == 1
    assert retries == []
    assert message.status == Status.FAILED
    assert message.error_code == code


def test_a_timeout_after_amazon_may_have_the_email_is_never_retried(
    queued: Callable[..., Message],
    monkeypatch: pytest.MonkeyPatch,
    retries: list[dict[str, Any]],
) -> None:
    amazon = _amazon(monkeypatch, ReadTimeoutError(endpoint_url="https://email.amazonaws.com"))

    with mock.patch.object(tasks, "release_send_quota") as release:
        message = _run(queued())

    assert amazon.calls == 1
    assert retries == []
    assert message.status == Status.FAILED
    assert message.error_code == "SEND_OUTCOME_UNKNOWN"
    release.assert_called_once()


def test_amazons_toolkit_never_retries_on_its_own() -> None:
    client = delivery.ses_client()

    assert client.meta.config.retries["total_max_attempts"] == 1


def test_two_copies_of_one_retry_send_only_once(
    queued: Callable[..., Message], monkeypatch: pytest.MonkeyPatch
) -> None:
    amazon = _amazon(monkeypatch, BUSY, None, None)
    scheduled: list[dict[str, Any]] = []
    monkeypatch.setattr(
        tasks.send_message, "apply_async", lambda args, kwargs, **o: scheduled.append(kwargs)
    )
    message = _run(queued())  # first try: busy, a retry is scheduled
    assert scheduled == [{"attempt": 1}]

    # Redis hands the same retry job to two workers.
    tasks.send_message(str(message.workspace_id), str(message.id), attempt=1)
    tasks.send_message(str(message.workspace_id), str(message.id), attempt=1)
    # The original first-try job delivered again does nothing either.
    tasks.send_message(str(message.workspace_id), str(message.id))

    message.refresh_from_db()
    assert amazon.calls == 2
    assert message.status == Status.SENT


def test_each_retry_checks_the_suppression_list_again(
    queued: Callable[..., Message], monkeypatch: pytest.MonkeyPatch
) -> None:
    amazon = _amazon(monkeypatch, BUSY, None)
    scheduled: list[dict[str, Any]] = []
    monkeypatch.setattr(
        tasks.send_message, "apply_async", lambda args, kwargs, **o: scheduled.append(kwargs)
    )
    message = _run(queued())
    # A bounce report blocks the address while the retry waits.
    Suppression.objects.create(
        workspace_id=message.workspace_id, email="abebe@example.com", reason="bounce"
    )

    tasks.send_message(str(message.workspace_id), str(message.id), **scheduled[0])

    message.refresh_from_db()
    assert amazon.calls == 1
    assert message.status == Status.FAILED
    assert message.error_code == "RECIPIENT_SUPPRESSED"


# --- Shared speed limit ------------------------------------------------------------


class _Clock:
    def __init__(self, start: float = 1_000.25) -> None:
        self.now = start

    def __call__(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.now += seconds


@pytest.fixture
def rate(monkeypatch: pytest.MonkeyPatch) -> Callable[[int], None]:
    def _set(per_second: int) -> None:
        monkeypatch.setattr(rate_limit, "max_send_rate", lambda: per_second)

    return _set


def test_recipients_share_one_allowance_per_second(rate: Callable[[int], None]) -> None:
    rate(3)
    clock = _Clock()

    assert rate_limit.acquire(2, clock=clock, sleep=clock.sleep)
    # Another worker (same shared cache) asks within the same second: it must wait.
    start = clock.now
    assert rate_limit.acquire(2, clock=clock, sleep=clock.sleep)
    assert int(clock.now) == int(start) + 1


def test_an_email_bigger_than_one_second_goes_alone_in_an_empty_second(
    rate: Callable[[int], None],
) -> None:
    rate(1)
    clock = _Clock()

    assert rate_limit.acquire(50, clock=clock, sleep=clock.sleep)
    assert not rate_limit.acquire(1, clock=clock, sleep=clock.sleep, max_wait=0)


def test_the_limiter_gives_up_after_waiting_too_long(rate: Callable[[int], None]) -> None:
    rate(1)
    clock = _Clock()
    full_seconds = range(int(clock.now), int(clock.now) + 20)
    for second in full_seconds:
        cache.set(rate_limit.WINDOW_KEY.format(second=second), 1, 60)

    assert not rate_limit.acquire(1, clock=clock, sleep=clock.sleep, max_wait=10)


def test_a_full_limiter_retries_the_send_later(
    queued: Callable[..., Message], monkeypatch: pytest.MonkeyPatch
) -> None:
    amazon = _amazon(monkeypatch)
    monkeypatch.setattr(rate_limit, "acquire", lambda units: False)
    scheduled: list[dict[str, Any]] = []
    monkeypatch.setattr(
        tasks.send_message,
        "apply_async",
        lambda args, kwargs, **o: scheduled.append({"kwargs": kwargs, **o}),
    )

    message = _run(queued())

    assert amazon.calls == 0
    assert message.status == Status.SENDING
    assert scheduled[0]["kwargs"] == {"attempt": 1}


def test_the_limiter_counts_every_recipient(
    queued: Callable[..., Message], monkeypatch: pytest.MonkeyPatch
) -> None:
    _amazon(monkeypatch)
    asked: list[int] = []

    def _acquire(units: int) -> bool:
        asked.append(units)
        return True

    monkeypatch.setattr(rate_limit, "acquire", _acquire)

    _run(queued(to=["a@example.com", "b@example.com", "c@example.com"]))

    assert asked == [3]


def test_the_rate_comes_from_amazon_and_is_remembered_for_10_minutes(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    asked: list[int] = []

    class _Account:
        def get_account(self) -> dict[str, Any]:
            asked.append(1)
            return {"SendQuota": {"MaxSendRate": 14.0}}

    monkeypatch.setattr(delivery, "ses_client", _Account)

    assert rate_limit.max_send_rate() == 14
    assert rate_limit.max_send_rate() == 14
    assert asked == [1]


def test_the_fallback_is_used_when_amazon_cannot_be_asked(
    settings: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings.AWS_SES_SEND_RATE_FALLBACK = 1.0

    class _Down:
        def get_account(self) -> dict[str, Any]:
            raise _client_error("InternalFailure", status=500)

    monkeypatch.setattr(delivery, "ses_client", _Down)

    assert rate_limit.max_send_rate() == 1


def test_mailpit_has_no_speed_limit(settings: Any, rate: Callable[[int], None]) -> None:
    settings.MAIL_TRANSPORT = "mailpit"
    rate(1)
    clock = _Clock()

    for _ in range(5):
        assert rate_limit.acquire(1, clock=clock, sleep=clock.sleep, max_wait=0)
