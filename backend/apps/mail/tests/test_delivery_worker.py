"""The delivery worker (docs/features/mail/delivery-worker.md), against a fake Amazon."""

from __future__ import annotations

import email
import smtplib
import uuid
from collections.abc import Callable, Iterator
from email.message import Message as ParsedEmail
from typing import Any, ClassVar

import boto3
import pytest
from botocore.exceptions import ClientError
from django.conf import settings as django_settings
from django.db import transaction
from moto import mock_aws
from moto.core.models import DEFAULT_ACCOUNT_ID
from moto.ses.models import ses_backends

from apps.mail.features.sending import delivery, services, tasks
from apps.mail.features.sending.delivery import LAKIO_MESSAGE_ID_HEADER, build_email
from apps.mail.models import Message

pytestmark = pytest.mark.django_db

SENDER_DOMAIN = "addispay.et"
SECRET_CODE = "482913"


@pytest.fixture
def fake_aws(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Start moto with fake credentials and a verified sender domain."""
    for name, value in {
        "AWS_ACCESS_KEY_ID": "testing",
        "AWS_SECRET_ACCESS_KEY": "testing",
        "AWS_SESSION_TOKEN": "testing",
    }.items():
        monkeypatch.setenv(name, value)
    with mock_aws():
        boto3.client("ses", region_name=django_settings.AWS_SES_REGION).verify_domain_identity(
            Domain=SENDER_DOMAIN
        )
        yield


@pytest.fixture
def domains_allow(monkeypatch: pytest.MonkeyPatch) -> None:
    """Stand in for the Domains feature: treat the sender domain as verified."""
    monkeypatch.setattr(tasks, "domain_may_send", lambda **_: True)


@pytest.fixture
def ses_calls(monkeypatch: pytest.MonkeyPatch) -> list[dict[str, Any]]:
    """Record every SES `send_email` call while still sending to the fake Amazon."""
    calls: list[dict[str, Any]] = []
    real_client = delivery.ses_client

    class _Recorder:
        def __init__(self) -> None:
            self._client = real_client()

        def send_email(self, **kwargs: Any) -> Any:
            calls.append(kwargs)
            return self._client.send_email(**kwargs)

    monkeypatch.setattr(delivery, "ses_client", _Recorder)
    return calls


def _sent_to_fake_amazon() -> list[Any]:
    backend = ses_backends[DEFAULT_ACCOUNT_ID][django_settings.AWS_SES_REGION]
    return list(backend.sent_messages)


@pytest.fixture
def queued(make_workspace: Callable[..., Any]) -> Callable[..., Message]:
    def _make(workspace: Any = None, **overrides: Any) -> Message:
        fields: dict[str, Any] = {
            "workspace": workspace or make_workspace(),
            "from_name": "AddisPay",
            "from_email": f"otp@{SENDER_DOMAIN}",
            "to": ["abebe@example.com"],
            "subject": "Your login code",
            "html": f"<p>Your code is <b>{SECRET_CODE}</b></p>",
            "text": f"Your code is {SECRET_CODE}",
        }
        fields.update(overrides)
        message: Message = Message.objects.create(**fields)
        return message

    return _make


def _run(message: Message, workspace_id: Any = None) -> Message:
    tasks.send_message(str(workspace_id or message.workspace_id), str(message.id))
    message.refresh_from_db()
    return message


@pytest.mark.usefixtures("fake_aws", "domains_allow")
def test_queued_message_is_sent_through_ses_with_its_tag(
    queued: Callable[..., Message], ses_calls: list[dict[str, Any]]
) -> None:
    message = _run(queued())

    assert message.status == Message.Status.SENT
    assert message.ses_message_id
    assert message.sent_at is not None
    assert message.error_code == ""
    assert len(ses_calls) == 1
    call = ses_calls[0]
    assert call["EmailTags"] == [{"Name": "lakio_message_id", "Value": str(message.id)}]
    assert call["Destination"] == {"ToAddresses": ["abebe@example.com"]}
    sent = _sent_to_fake_amazon()
    assert len(sent) == 1
    assert sent[0].id == message.ses_message_id
    parsed = email.message_from_string(sent[0].raw_data)
    assert parsed[LAKIO_MESSAGE_ID_HEADER] == str(message.id)


@pytest.mark.usefixtures("fake_aws", "domains_allow")
def test_running_the_job_twice_sends_once(queued: Callable[..., Message]) -> None:
    message = queued()

    _run(message)
    _run(message)

    assert len(_sent_to_fake_amazon()) == 1


@pytest.mark.usefixtures("fake_aws", "domains_allow")
def test_wrong_workspace_id_finds_nothing(
    queued: Callable[..., Message], make_workspace: Callable[..., Any]
) -> None:
    message = queued()

    _run(message, workspace_id=make_workspace(name="Other").id)

    assert message.status == Message.Status.QUEUED
    assert _sent_to_fake_amazon() == []


@pytest.mark.usefixtures("fake_aws", "domains_allow")
@pytest.mark.parametrize("status", ["SANDBOX", "SUSPENDED", "ARCHIVED"])
def test_workspace_paused_after_queuing_fails_without_sending(
    queued: Callable[..., Message], make_workspace: Callable[..., Any], status: str
) -> None:
    workspace = make_workspace()
    message = queued(workspace)
    workspace.status = status
    workspace.save(update_fields=["status"])

    message = _run(message)

    assert message.status == Message.Status.FAILED
    assert message.error_code == "WORKSPACE_NOT_ACTIVE"
    assert _sent_to_fake_amazon() == []


@pytest.mark.usefixtures("fake_aws")
def test_unverified_domain_fails_without_sending(
    queued: Callable[..., Message], make_workspace: Callable[..., Any]
) -> None:
    message = _run(queued(workspace=make_workspace(sending_domain=None)))

    assert message.status == Message.Status.FAILED
    assert message.error_code == "DOMAIN_NOT_VERIFIED"
    assert _sent_to_fake_amazon() == []


@pytest.mark.usefixtures("fake_aws", "domains_allow")
def test_ses_rejection_fails_and_never_logs_the_body(
    queued: Callable[..., Message], caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level("DEBUG")  # Even at DEBUG, AWS libraries stay pinned to WARNING.

    message = _run(queued(from_email="otp@not-verified.example"))

    assert message.status == Message.Status.FAILED
    assert message.error_code == "SES_REJECTED"
    assert "not-verified.example" in message.error_message
    assert message.sent_at is None
    assert SECRET_CODE not in caplog.text
    assert "abebe@example.com" not in caplog.text


@pytest.mark.usefixtures("domains_allow")
@pytest.mark.parametrize(
    ("error", "code"),
    [
        (
            ClientError(
                {"Error": {"Code": "MessageRejected", "Message": "Rejected"}},
                "SendEmail",
            ),
            "SES_REJECTED",
        ),
    ],
    ids=["rejected"],
)
def test_ses_errors_are_recorded(
    queued: Callable[..., Message],
    monkeypatch: pytest.MonkeyPatch,
    error: ClientError,
    code: str,
) -> None:
    class _Failing:
        def send_email(self, **kwargs: Any) -> Any:
            raise error

    monkeypatch.setattr(delivery, "ses_client", _Failing)

    message = _run(queued())

    assert message.status == Message.Status.FAILED
    assert message.error_code == code


class _FakeSmtp:
    sent: ClassVar[list[tuple[Any, str, list[str]]]] = []

    def __init__(self, host: str, port: int, timeout: float) -> None:
        self.address = (host, port)

    def __enter__(self) -> _FakeSmtp:
        return self

    def __exit__(self, *exc: object) -> None:
        return None

    def send_message(self, msg: Any, from_addr: str, to_addrs: list[str]) -> None:
        _FakeSmtp.sent.append((msg, from_addr, to_addrs))


def test_mailpit_mode_delivers_to_the_local_inbox(
    queued: Callable[..., Message], settings: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings.MAIL_TRANSPORT = "mailpit"
    _FakeSmtp.sent = []
    monkeypatch.setattr(smtplib, "SMTP", _FakeSmtp)

    message = _run(queued())

    assert message.status == Message.Status.SENT
    assert message.ses_message_id == ""
    assert len(_FakeSmtp.sent) == 1
    _, from_addr, to_addrs = _FakeSmtp.sent[0]
    assert from_addr == f"otp@{SENDER_DOMAIN}"
    assert to_addrs == ["abebe@example.com"]


def test_mailpit_unreachable_is_retried_then_a_transport_error(
    queued: Callable[..., Message], settings: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings.MAIL_TRANSPORT = "mailpit"
    attempts: list[int] = []

    def _refuse(*args: Any, **kwargs: Any) -> Any:
        attempts.append(1)
        raise ConnectionRefusedError

    monkeypatch.setattr(smtplib, "SMTP", _refuse)
    # Run each scheduled retry straight away instead of after its wait.
    monkeypatch.setattr(
        tasks.send_message,
        "apply_async",
        lambda args, kwargs, **options: tasks.send_message(*args, **kwargs),
    )

    message = _run(queued())

    assert len(attempts) == 4
    assert message.status == Message.Status.FAILED
    assert message.error_code == "TRANSPORT_ERROR"


def _parse(message: Message) -> ParsedEmail:
    return email.message_from_bytes(build_email(message).as_bytes())


def test_built_email_has_headers_and_both_parts(queued: Callable[..., Message]) -> None:
    message = queued(to=["abebe@example.com", "sara@example.com"], reply_to="help@addispay.et")

    parsed = _parse(message)

    assert parsed["From"] == "AddisPay <otp@addispay.et>"
    assert parsed["To"] == "abebe@example.com, sara@example.com"
    assert parsed["Subject"] == "Your login code"
    assert parsed["Reply-To"] == "help@addispay.et"
    assert parsed["Date"]
    assert parsed["Message-ID"].endswith("@addispay.et>")
    assert parsed[LAKIO_MESSAGE_ID_HEADER] == str(message.id)
    assert parsed.get_content_type() == "multipart/alternative"
    payload = parsed.get_payload()
    assert isinstance(payload, list)
    parts = [part.get_content_type() for part in payload if isinstance(part, ParsedEmail)]
    assert parts == ["text/plain", "text/html"]


@pytest.mark.parametrize(
    ("html", "text", "content_type"),
    [("<p>Hi</p>", "", "text/html"), ("", "Hi", "text/plain")],
)
def test_built_email_with_one_part(
    queued: Callable[..., Message], html: str, text: str, content_type: str
) -> None:
    parsed = _parse(queued(html=html, text=text))
    assert parsed.get_content_type() == content_type


def test_built_email_encodes_non_ascii_names_and_subjects(
    queued: Callable[..., Message],
) -> None:
    message = queued(from_name="አዲስ ፔይ", subject="የመግቢያ ኮድ")

    raw = build_email(message).as_bytes()

    raw.decode("ascii")  # Every header is ASCII-safe on the wire.
    parsed = email.message_from_bytes(raw, policy=email.policy.default)
    assert str(parsed["From"]) == "አዲስ ፔይ <otp@addispay.et>"
    assert str(parsed["Subject"]) == "የመግቢያ ኮድ"


def test_send_is_queued_only_after_commit_on_the_send_queue(
    make_workspace: Callable[..., Any],
    make_api_key: Callable[..., Any],
    settings: Any,
    monkeypatch: pytest.MonkeyPatch,
    django_capture_on_commit_callbacks: Any,
) -> None:
    settings.MAIL_TRANSPORT = "mailpit"
    calls: list[dict[str, Any]] = []
    monkeypatch.setattr(tasks.send_message, "apply_async", lambda **kw: calls.append(kw))
    workspace = make_workspace()
    raw, _ = make_api_key(workspace)
    from rest_framework.test import APIClient

    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {raw}")
    body = {"from": "otp@addispay.et", "to": "abebe@example.com", "subject": "Hi", "text": "x"}

    with django_capture_on_commit_callbacks(execute=False) as callbacks:
        resp = client.post("/v1/emails", body, format="json")
        assert calls == []

    assert resp.status_code == 202
    assert len(callbacks) == 1
    callbacks[0]()
    assert calls == [{"args": [str(workspace.id), resp.json()["id"]], "queue": "send"}]


def test_no_job_is_queued_when_the_save_is_rolled_back(
    make_workspace: Callable[..., Any],
    make_api_key: Callable[..., Any],
    settings: Any,
    django_capture_on_commit_callbacks: Any,
) -> None:
    settings.MAIL_TRANSPORT = "mailpit"
    workspace = make_workspace()
    _, key = make_api_key(workspace)
    from apps.accounts.facade import ApiKeyPrincipalDTO

    principal = ApiKeyPrincipalDTO(
        key_id=key.id,
        workspace_id=workspace.id,
        environment="LIVE",
        scopes=("sending_access",),
        workspace_status="ACTIVE",
        workspace_is_disabled=False,
    )
    data = {"from": ("", "otp@addispay.et"), "to": ["a@example.com"], "subject": "Hi", "text": "x"}

    with (
        django_capture_on_commit_callbacks(execute=False) as callbacks,
        pytest.raises(RuntimeError),
        transaction.atomic(),
    ):
        services.create_message(principal=principal, data=data)
        raise RuntimeError("the surrounding work failed")

    assert callbacks == []
    assert not Message.objects.exists()


@pytest.mark.usefixtures("fake_aws", "domains_allow")
def test_quota_is_committed_on_send_and_released_on_failure(
    queued: Callable[..., Message],
    make_workspace: Callable[..., Any],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    events: list[tuple[str, uuid.UUID]] = []
    monkeypatch.setattr(
        tasks, "commit_send_quota", lambda **kw: events.append(("commit", kw["message_id"]))
    )
    monkeypatch.setattr(
        tasks, "release_send_quota", lambda **kw: events.append(("release", kw["message_id"]))
    )
    sent = queued()
    paused_ws = make_workspace(name="Paused", status="SUSPENDED")
    failed = queued(paused_ws)

    _run(sent)
    _run(failed)

    assert events == [("commit", sent.id), ("release", failed.id)]


def test_send_reserves_quota_for_each_recipient(
    make_workspace: Callable[..., Any],
    make_api_key: Callable[..., Any],
    settings: Any,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    settings.MAIL_TRANSPORT = "mailpit"
    reservations: list[int] = []
    monkeypatch.setattr(
        services, "reserve_send_quota", lambda **kw: reservations.append(kw["units"])
    )
    raw, _ = make_api_key(make_workspace())
    from rest_framework.test import APIClient

    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {raw}")
    body = {
        "from": "otp@addispay.et",
        "to": ["a@example.com", "b@example.com", "c@example.com"],
        "subject": "Hi",
        "text": "x",
    }

    assert client.post("/v1/emails", body, format="json").status_code == 202
    assert reservations == [3]


def test_send_task_is_registered_and_routed_to_the_send_queue() -> None:
    from config.celery import app

    assert tasks.SEND_MESSAGE_TASK in app.tasks
    assert django_settings.CELERY_TASK_ROUTES[tasks.SEND_MESSAGE_TASK] == {"queue": "send"}
    assert django_settings.CELERY_WORKER_PREFETCH_MULTIPLIER == 1
