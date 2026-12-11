"""Amazon's SES reports through SNS (ADR-0022, docs/features/mail/ses-feedback.md).

The sample reports follow Amazon's published formats; they are signed here with a
test certificate made on the fly, which stands in for Amazon's.
"""

from __future__ import annotations

import base64
import json
import uuid
from collections.abc import Callable, Iterator
from datetime import UTC, datetime, timedelta
from typing import Any

import pytest
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.x509.oid import NameOID
from django.test import Client
from django.utils import timezone

from apps.mail.features.sending import delivery
from apps.mail.features.sns_feedback import services, verification
from apps.mail.models import Message, MessageEvent, SesReport

URL = "/webhooks/ses/"
TOPIC = "arn:aws:sns:eu-west-1:123456789012:lakio-ses-events"
CERT_URL = "https://sns.eu-west-1.amazonaws.com/SimpleNotificationService-test.pem"
SUBSCRIBE_URL = "https://sns.eu-west-1.amazonaws.com/?Action=ConfirmSubscription&Token=abc"
S = Message.Status
Kind = MessageEvent.Kind


def _key_and_pem() -> tuple[rsa.RSAPrivateKey, bytes]:
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "sns.amazonaws.com")])
    now = datetime.now(UTC)
    cert = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - timedelta(days=1))
        .not_valid_after(now + timedelta(days=1))
        .sign(key, hashes.SHA256())
    )
    return key, cert.public_bytes(serialization.Encoding.PEM)


AMAZON_KEY, AMAZON_PEM = _key_and_pem()
OTHER_KEY, _ = _key_and_pem()


@pytest.fixture(autouse=True)
def amazon(settings: Any, monkeypatch: pytest.MonkeyPatch) -> Iterator[list[str]]:
    """Trust TOPIC and serve the test certificate; record every URL fetched from 'Amazon'."""
    settings.AWS_SNS_TOPIC_ARNS = [TOPIC]
    fetched: list[str] = []

    def fake_fetch(url: str) -> bytes:
        fetched.append(url)
        return AMAZON_PEM if url == CERT_URL else b"<ConfirmSubscriptionResponse/>"

    monkeypatch.setattr(verification, "fetch_from_amazon", fake_fetch)
    yield fetched


def _sign(envelope: dict[str, Any], key: rsa.RSAPrivateKey = AMAZON_KEY) -> dict[str, Any]:
    algorithm = hashes.SHA256() if envelope["SignatureVersion"] == "2" else hashes.SHA1()
    data = verification._string_to_sign(envelope, envelope["Type"])
    envelope["Signature"] = base64.b64encode(key.sign(data, padding.PKCS1v15(), algorithm)).decode()
    return envelope


def _envelope(
    event: dict[str, Any],
    *,
    kind: str = "Notification",
    version: str = "2",
    published: datetime | None = None,
    sns_id: str | None = None,
    topic: str = TOPIC,
    cert_url: str = CERT_URL,
    key: rsa.RSAPrivateKey = AMAZON_KEY,
) -> dict[str, Any]:
    envelope: dict[str, Any] = {
        "Type": kind,
        "MessageId": sns_id or str(uuid.uuid4()),
        "TopicArn": topic,
        "Message": json.dumps(event),
        "Timestamp": (published or timezone.now()).strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
        "SignatureVersion": version,
        "SigningCertURL": cert_url,
    }
    if kind == "SubscriptionConfirmation":
        envelope["Token"] = "abc"
        envelope["SubscribeURL"] = SUBSCRIBE_URL
    return _sign(envelope, key)


def _post(envelope: Any, raw: bytes | None = None) -> Any:
    body = raw if raw is not None else json.dumps(envelope).encode()
    # SNS sends JSON labelled as plain text.
    return Client(enforce_csrf_checks=True).post(
        URL, data=body, content_type="text/plain; charset=UTF-8"
    )


def _mail(
    message: Message | None, *, ses_id: str = "0102-ses-1", tag: bool = True
) -> dict[str, Any]:
    mail: dict[str, Any] = {
        "timestamp": "2026-12-11T09:00:00.000Z",
        "source": "otp@addispay.et",
        "messageId": ses_id,
        "destination": list(message.to) if message else ["x@example.com"],
    }
    if tag and message is not None:
        mail["tags"] = {
            delivery.SES_MESSAGE_TAG: [str(message.id)],
            "ses:configuration-set": ["lakio"],
        }
    return mail


def delivery_event(message: Message, recipients: list[str] | None = None) -> dict[str, Any]:
    return {
        "eventType": "Delivery",
        "mail": _mail(message),
        "delivery": {
            "timestamp": "2026-12-11T09:00:02.000Z",
            "recipients": recipients or list(message.to),
            "smtpResponse": "250 2.0.0 OK",
        },
    }


def bounce_event(
    message: Message, recipient: str, bounce_type: str = "Permanent"
) -> dict[str, Any]:
    return {
        "eventType": "Bounce",
        "mail": _mail(message),
        "bounce": {
            "bounceType": bounce_type,
            "bounceSubType": "General",
            "bouncedRecipients": [
                {
                    "emailAddress": recipient,
                    "action": "failed",
                    "status": "5.1.1",
                    "diagnosticCode": "smtp; 550 5.1.1 user unknown",
                }
            ],
            "timestamp": "2026-12-11T09:00:03.000Z",
            "feedbackId": "feedback-1",
        },
    }


def complaint_event(message: Message, recipient: str) -> dict[str, Any]:
    return {
        "eventType": "Complaint",
        "mail": _mail(message),
        "complaint": {
            "complainedRecipients": [{"emailAddress": recipient}],
            "timestamp": "2026-12-11T10:00:00.000Z",
            "feedbackId": "feedback-2",
            "complaintFeedbackType": "abuse",
        },
    }


@pytest.fixture
def sent(make_workspace: Callable[..., Any]) -> Callable[..., Message]:
    def _make(to: list[str] | None = None, workspace: Any = None, **fields: Any) -> Message:
        message: Message = Message.objects.create(
            workspace=workspace or make_workspace(),
            from_email="otp@addispay.et",
            to=to or ["abebe@example.com"],
            subject="Your code",
            text="Your code",
            status=S.SENT,
            ses_message_id=fields.pop("ses_message_id", "0102-ses-1"),
            **fields,
        )
        return message

    return _make


def _apply(event: dict[str, Any]) -> SesReport:
    """Save a report as the endpoint would, and run its job."""
    report = SesReport.objects.create(
        sns_message_id=str(uuid.uuid4()),
        topic_arn=TOPIC,
        payload=event,
        published_at=timezone.now(),
    )
    services.apply_report(report.id)
    report.refresh_from_db()
    return report


# --- The endpoint's checks --------------------------------------------------------


@pytest.mark.django_db
@pytest.mark.parametrize("version", ["1", "2"])
def test_genuine_report_is_saved_and_queued_after_commit(
    sent: Callable[..., Message], version: str, django_capture_on_commit_callbacks: Any
) -> None:
    message = sent()
    with django_capture_on_commit_callbacks(execute=False) as callbacks:
        resp = _post(_envelope(delivery_event(message), version=version))

    assert resp.status_code == 200
    assert resp.json()["code"] == "RECEIVED"
    report = SesReport.objects.get()
    assert report.payload["eventType"] == "Delivery"
    assert report.processed_at is None
    assert len(callbacks) == 1


@pytest.mark.django_db
def test_report_is_applied_by_the_background_job(
    sent: Callable[..., Message], django_capture_on_commit_callbacks: Any, monkeypatch: Any
) -> None:
    message = sent()
    monkeypatch.setattr(
        services, "enqueue_report", lambda report_id: services.apply_report(report_id)
    )
    with django_capture_on_commit_callbacks(execute=True):
        _post(_envelope(bounce_event(message, "abebe@example.com")))

    message.refresh_from_db()
    assert message.status == S.BOUNCED
    assert SesReport.objects.get().outcome == SesReport.Outcome.APPLIED


@pytest.mark.django_db
def test_tampered_report_is_refused(sent: Callable[..., Message]) -> None:
    message = sent()
    envelope = _envelope(delivery_event(message))
    envelope["Message"] = json.dumps(bounce_event(message, "abebe@example.com"))

    resp = _post(envelope)

    assert resp.status_code == 403
    assert resp.json()["code"] == "BAD_SIGNATURE"
    assert SesReport.objects.count() == 0


@pytest.mark.django_db
def test_report_signed_by_someone_else_is_refused(sent: Callable[..., Message]) -> None:
    resp = _post(_envelope(delivery_event(sent()), key=OTHER_KEY))

    assert resp.status_code == 403
    assert resp.json()["code"] == "BAD_SIGNATURE"
    assert SesReport.objects.count() == 0


@pytest.mark.django_db
def test_report_from_another_topic_is_refused_before_any_fetch(
    sent: Callable[..., Message], amazon: list[str]
) -> None:
    other = "arn:aws:sns:eu-west-1:999999999999:attacker-topic"
    resp = _post(_envelope(delivery_event(sent()), topic=other))

    assert resp.status_code == 403
    assert resp.json()["code"] == "UNTRUSTED_TOPIC"
    assert amazon == []


@pytest.mark.django_db
def test_no_trusted_topic_configured_refuses_everything(
    sent: Callable[..., Message], settings: Any
) -> None:
    settings.AWS_SNS_TOPIC_ARNS = []

    assert _post(_envelope(delivery_event(sent()))).status_code == 403


@pytest.mark.django_db
@pytest.mark.parametrize("age", [timedelta(hours=1, minutes=1), timedelta(minutes=-10)])
def test_old_or_future_report_is_refused(sent: Callable[..., Message], age: timedelta) -> None:
    resp = _post(_envelope(delivery_event(sent()), published=timezone.now() - age))

    assert resp.status_code == 403
    assert resp.json()["code"] == "STALE"
    assert SesReport.objects.count() == 0


@pytest.mark.django_db
def test_report_59_minutes_old_is_accepted(sent: Callable[..., Message]) -> None:
    resp = _post(
        _envelope(delivery_event(sent()), published=timezone.now() - timedelta(minutes=59))
    )

    assert resp.status_code == 200


@pytest.mark.django_db
@pytest.mark.parametrize(
    "cert_url",
    [
        "http://sns.eu-west-1.amazonaws.com/cert.pem",
        "https://sns.eu-west-1.amazonaws.com.evil.example/cert.pem",
        "https://evil.example/sns.eu-west-1.amazonaws.com/cert.pem",
        "https://sns.eu-west-1.amazonaws.com:8443/cert.pem",
        "https://user@sns.eu-west-1.amazonaws.com/cert.pem",
        "https://sns.eu-west-1.amazonaws.com/cert.txt",
    ],
)
def test_certificate_from_anywhere_but_amazon_is_never_fetched(
    sent: Callable[..., Message], amazon: list[str], cert_url: str
) -> None:
    resp = _post(_envelope(delivery_event(sent()), cert_url=cert_url))

    assert resp.status_code == 403
    assert resp.json()["code"] == "UNTRUSTED_CERTIFICATE"
    assert amazon == []


@pytest.mark.django_db
def test_unknown_signature_version_is_refused(sent: Callable[..., Message]) -> None:
    envelope = _envelope(delivery_event(sent()))
    envelope["SignatureVersion"] = "3"

    assert _post(envelope).json()["code"] == "BAD_SIGNATURE"


@pytest.mark.django_db
def test_repeated_report_is_saved_and_queued_once(
    sent: Callable[..., Message], django_capture_on_commit_callbacks: Any
) -> None:
    envelope = _envelope(delivery_event(sent()))
    with django_capture_on_commit_callbacks(execute=False) as callbacks:
        first = _post(envelope)
        again = _post(envelope)

    assert first.json()["code"] == "RECEIVED"
    assert again.status_code == 200
    assert again.json()["code"] == "DUPLICATE"
    assert SesReport.objects.count() == 1
    assert len(callbacks) == 1


@pytest.mark.django_db
@pytest.mark.parametrize(
    "raw",
    [b"not json", b"[]", json.dumps({"Type": "Notification"}).encode()],
    ids=["not-json", "not-object", "missing-fields"],
)
def test_malformed_request_is_refused(raw: bytes) -> None:
    resp = _post(None, raw=raw)

    assert resp.status_code == 400
    assert SesReport.objects.count() == 0


@pytest.mark.django_db
def test_signed_report_whose_inner_message_is_not_json_is_refused() -> None:
    envelope: dict[str, Any] = _envelope({})
    envelope["Message"] = "not json"
    _sign(envelope)

    assert _post(envelope).status_code == 400


@pytest.mark.django_db
def test_too_large_request_is_refused_unread() -> None:
    resp = _post(None, raw=b"x" * (300 * 1024 + 1))

    assert resp.status_code == 413


@pytest.mark.django_db
def test_only_post_is_allowed() -> None:
    assert Client().get(URL).status_code == 405


@pytest.mark.django_db
def test_amazon_unreachable_asks_amazon_to_retry(
    sent: Callable[..., Message], monkeypatch: pytest.MonkeyPatch
) -> None:
    def unreachable(url: str) -> bytes:
        raise verification.RejectedReport("AMAZON_UNREACHABLE", status=503)

    monkeypatch.setattr(verification, "fetch_from_amazon", unreachable)

    assert _post(_envelope(delivery_event(sent()))).status_code == 503


@pytest.mark.django_db
def test_subscription_is_confirmed_through_amazons_link(amazon: list[str]) -> None:
    resp = _post(_envelope({}, kind="SubscriptionConfirmation"))

    assert resp.status_code == 200
    assert resp.json()["code"] == "SUBSCRIPTION_CONFIRMED"
    assert amazon == [CERT_URL, SUBSCRIBE_URL]


@pytest.mark.django_db
def test_subscription_for_another_topic_is_never_confirmed(amazon: list[str]) -> None:
    other = "arn:aws:sns:eu-west-1:999999999999:attacker-topic"
    resp = _post(_envelope({}, kind="SubscriptionConfirmation", topic=other))

    assert resp.status_code == 403
    assert amazon == []


@pytest.mark.parametrize(
    ("url", "ok"),
    [
        (SUBSCRIBE_URL, True),
        ("https://sns.cn-north-1.amazonaws.com.cn/x.pem", True),
        ("https://sns.amazonaws.com.evil.example/x", False),
        ("https://evil.example/?u=sns.eu-west-1.amazonaws.com", False),
        ("ftp://sns.eu-west-1.amazonaws.com/x", False),
    ],
)
def test_only_amazon_sns_urls_are_fetched(url: str, ok: bool) -> None:
    assert verification.is_amazon_sns_url(url) is ok


# --- Applying a report ------------------------------------------------------------


@pytest.mark.django_db
def test_delivery_marks_delivered_with_one_event_per_address(
    sent: Callable[..., Message],
) -> None:
    message = sent(to=["abebe@example.com", "sara@example.com"])

    report = _apply(delivery_event(message))

    message.refresh_from_db()
    assert report.outcome == SesReport.Outcome.APPLIED
    assert message.status == S.DELIVERED
    events = MessageEvent.objects.for_workspace(message.workspace_id).filter(message=message)
    assert sorted(e.recipient for e in events) == ["abebe@example.com", "sara@example.com"]
    assert {e.kind for e in events} == {Kind.DELIVERED}


@pytest.mark.django_db
@pytest.mark.parametrize("bounce_type", ["Permanent", "Undetermined", "SomethingNew"])
def test_hard_or_unclear_bounce_marks_bounced(
    sent: Callable[..., Message], bounce_type: str
) -> None:
    message = sent()

    _apply(bounce_event(message, "abebe@example.com", bounce_type))

    message.refresh_from_db()
    assert message.status == S.BOUNCED
    event = MessageEvent.objects.get(message=message)
    assert event.kind == Kind.BOUNCED
    assert event.detail["bounce_type"] == bounce_type
    assert event.detail["diagnostic_code"] == "smtp; 550 5.1.1 user unknown"


@pytest.mark.django_db
def test_soft_bounce_is_timeline_only(sent: Callable[..., Message]) -> None:
    message = sent()

    _apply(bounce_event(message, "abebe@example.com", "Transient"))

    message.refresh_from_db()
    assert message.status == S.SENT
    assert MessageEvent.objects.get(message=message).kind == Kind.SOFT_BOUNCED


@pytest.mark.django_db
def test_complaint_marks_complained(sent: Callable[..., Message]) -> None:
    message = sent()
    _apply(delivery_event(message))

    _apply(complaint_event(message, "abebe@example.com"))

    message.refresh_from_db()
    assert message.status == S.COMPLAINED
    assert MessageEvent.objects.get(message=message, kind=Kind.COMPLAINED).detail == {
        "feedback_type": "abuse",
        "sub_type": "",
    }


@pytest.mark.django_db
def test_late_delivery_after_bounce_keeps_bounced(sent: Callable[..., Message]) -> None:
    message = sent(to=["abebe@example.com", "sara@example.com"])

    _apply(bounce_event(message, "sara@example.com"))
    _apply(delivery_event(message, ["abebe@example.com"]))

    message.refresh_from_db()
    assert message.status == S.BOUNCED
    assert MessageEvent.objects.filter(message=message).count() == 2


@pytest.mark.django_db
def test_applying_the_same_report_twice_adds_nothing(sent: Callable[..., Message]) -> None:
    message = sent()
    report = _apply(delivery_event(message))
    report.processed_at = None
    report.save()

    services.apply_report(report.id)

    assert MessageEvent.objects.filter(message=message).count() == 1


@pytest.mark.django_db
def test_report_for_unknown_message_changes_nothing() -> None:
    event = delivery_event(Message(id=uuid.uuid4(), to=["abebe@example.com"]))

    report = _apply(event)

    assert report.outcome == SesReport.Outcome.NO_MESSAGE
    assert MessageEvent.objects.count() == 0


@pytest.mark.django_db
def test_found_by_amazons_id_when_there_is_no_tag(sent: Callable[..., Message]) -> None:
    message = sent()
    event = {
        "notificationType": "Bounce",
        **{k: v for k, v in bounce_event(message, "abebe@example.com").items() if k != "eventType"},
    }
    event["mail"] = _mail(message, tag=False)

    _apply(event)

    message.refresh_from_db()
    assert message.status == S.BOUNCED


@pytest.mark.django_db
def test_tag_and_amazon_id_that_disagree_are_trusted_by_neither(
    sent: Callable[..., Message],
) -> None:
    message = sent()
    event = bounce_event(message, "abebe@example.com")
    event["mail"]["messageId"] = "0102-someone-elses-email"

    report = _apply(event)

    message.refresh_from_db()
    assert report.outcome == SesReport.Outcome.NO_MESSAGE
    assert message.status == S.SENT


@pytest.mark.django_db
def test_address_not_on_the_message_is_ignored(sent: Callable[..., Message]) -> None:
    message = sent()

    report = _apply(bounce_event(message, "stranger@example.com"))

    message.refresh_from_db()
    assert report.outcome == SesReport.Outcome.IGNORED
    assert message.status == S.SENT
    assert MessageEvent.objects.count() == 0


@pytest.mark.django_db
def test_events_belong_to_the_messages_own_workspace(
    sent: Callable[..., Message], make_workspace: Callable[..., Any]
) -> None:
    first = sent()
    second = sent(workspace=make_workspace(sending_domain=None), ses_message_id="0102-ses-2")
    event = bounce_event(second, "abebe@example.com")
    event["mail"]["messageId"] = "0102-ses-2"

    _apply(event)

    assert MessageEvent.objects.for_workspace(first.workspace_id).count() == 0
    assert MessageEvent.objects.for_workspace(second.workspace_id).count() == 1
    first.refresh_from_db()
    assert first.status == S.SENT


@pytest.mark.django_db
def test_simulator_address_is_marked_simulated(sent: Callable[..., Message]) -> None:
    message = sent(to=["bounce@simulator.amazonses.com"])

    _apply(bounce_event(message, "bounce@simulator.amazonses.com"))

    assert MessageEvent.objects.get(message=message).simulated is True


@pytest.mark.django_db
def test_report_fills_in_a_missing_amazon_id(sent: Callable[..., Message]) -> None:
    message = sent(ses_message_id="")
    message.status = S.SENDING
    message.save()

    _apply(delivery_event(message))

    message.refresh_from_db()
    assert message.ses_message_id == "0102-ses-1"
    assert message.status == S.DELIVERED


@pytest.mark.django_db
def test_events_lakio_does_not_use_are_ignored(sent: Callable[..., Message]) -> None:
    message = sent()

    report = _apply({"eventType": "Open", "mail": _mail(message), "open": {}})

    assert report.outcome == SesReport.Outcome.IGNORED
    assert MessageEvent.objects.count() == 0


# --- Sends carry the configuration set ---------------------------------------------


@pytest.mark.django_db
@pytest.mark.parametrize("config_set", ["", "lakio-events"])
def test_ses_send_carries_the_configuration_set_when_set(
    sent: Callable[..., Message], settings: Any, monkeypatch: pytest.MonkeyPatch, config_set: str
) -> None:
    settings.MAIL_TRANSPORT = "ses"
    settings.AWS_SES_CONFIGURATION_SET = config_set
    calls: list[dict[str, Any]] = []

    class _Client:
        def send_email(self, **kwargs: Any) -> dict[str, str]:
            calls.append(kwargs)
            return {"MessageId": "0102-new"}

    monkeypatch.setattr(delivery, "ses_client", _Client)

    delivery.deliver(sent())

    assert calls[0].get("ConfigurationSetName", "") == config_set
