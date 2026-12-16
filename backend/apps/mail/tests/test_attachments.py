"""Attachments: checks, private storage, sending, retention (docs/features/mail/attachments.md)."""

from __future__ import annotations

import base64
import email
import json
from collections.abc import Callable, Iterator
from datetime import timedelta
from email.message import Message as ParsedEmail
from typing import Any
from unittest import mock

import boto3
import pytest
from django.conf import settings
from django.utils import timezone
from moto import mock_aws
from moto.core.models import DEFAULT_ACCOUNT_ID
from moto.ses.models import ses_backends
from rest_framework.test import APIClient

from apps.mail.features.sending import services, tasks
from apps.mail.features.sweeps import services as sweeps
from apps.mail.models import Attachment, Message
from apps.mail.models.attachment import MAX_ATTACHMENT_TOTAL_BYTES
from core import storage

pytestmark = pytest.mark.django_db

SEND_URL = "/v1/emails"
BATCH_URL = "/v1/emails/batch"
PDF = b"%PDF-1.4 invoice 1001 for Abebe"
PNG = b"\x89PNG\r\n\x1a\n logo bytes"


@pytest.fixture
def fake_aws(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """A fake Amazon (S3 and SES) with fake credentials and a verified sender domain."""
    for name, value in {
        "AWS_ACCESS_KEY_ID": "testing",
        "AWS_SECRET_ACCESS_KEY": "testing",
        "AWS_SESSION_TOKEN": "testing",
    }.items():
        monkeypatch.setenv(name, value)
    with mock_aws():
        boto3.client("ses", region_name=settings.AWS_SES_REGION).verify_domain_identity(
            Domain="addispay.et"
        )
        yield


@pytest.fixture
def workspace(make_workspace: Callable[..., Any]) -> Any:
    return make_workspace()


@pytest.fixture
def live_key(workspace: Any, make_api_key: Callable[..., Any]) -> str:
    raw, _ = make_api_key(workspace)
    return str(raw)


def _b64(data: bytes) -> str:
    return base64.b64encode(data).decode()


def _file(**changes: Any) -> dict[str, Any]:
    return {"filename": "invoice-1001.pdf", "content": _b64(PDF), **changes}


def _email(**changes: Any) -> dict[str, Any]:
    return {
        "from": "AddisPay <billing@addispay.et>",
        "to": ["abebe@example.com"],
        "subject": "Your invoice",
        "html": '<p>Invoice attached.</p><img src="cid:logo">',
        "text": "Invoice attached.",
        "attachments": [_file()],
        **changes,
    }


def _send(raw_key: str, body: dict[str, Any], **headers: str) -> Any:
    client = APIClient(enforce_csrf_checks=True)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {raw_key}", **headers)
    return client.post(SEND_URL, body, format="json")


def _stored_keys() -> list[str]:
    s3 = boto3.client("s3", region_name=settings.S3_REGION)
    try:
        listing = s3.list_objects_v2(Bucket=settings.S3_BUCKET_NAME)
    except s3.exceptions.NoSuchBucket:
        return []
    return sorted(item["Key"] for item in listing.get("Contents", []))


def _run_worker(message: Message) -> Message:
    tasks.send_message(str(message.workspace_id), str(message.id))
    message.refresh_from_db()
    return message


def _sent_email() -> ParsedEmail:
    sent = list(ses_backends[DEFAULT_ACCOUNT_ID][settings.AWS_SES_REGION].sent_messages)
    assert len(sent) == 1
    return email.message_from_string(sent[0].raw_data)


def _error_fields(resp: Any) -> dict[str, Any]:
    details: dict[str, Any] = resp.json()["details"]
    return details


# --- Saving -----------------------------------------------------------------------------


@pytest.mark.usefixtures("fake_aws")
def test_files_are_stored_privately_by_workspace_and_recorded_without_their_bytes(
    live_key: str, workspace: Any
) -> None:
    resp = _send(live_key, _email())

    assert resp.status_code == 202
    message = Message.objects.get(pk=resp.json()["id"])
    [attachment] = Attachment.objects.for_workspace(workspace).filter(message=message)
    assert attachment.filename == "invoice-1001.pdf"
    assert attachment.content_type == "application/pdf"  # guessed from the name
    assert attachment.size == len(PDF)
    assert attachment.disposition == "attachment"
    assert attachment.storage_key == f"attachments/{workspace.id}/{message.id}/0"
    assert _stored_keys() == [attachment.storage_key]
    assert storage.get_object(key=attachment.storage_key) == PDF
    # The bytes never sit in the database.
    assert PDF.decode() not in json.dumps(list(Attachment.objects.values()), default=str)


@pytest.mark.usefixtures("fake_aws", "domains_allow")
def test_amharic_file_names_are_kept_and_sent(live_key: str) -> None:
    name = "ደረሰኝ-1001.pdf"
    resp = _send(live_key, _email(attachments=[_file(filename=name)]))

    _run_worker(Message.objects.get(pk=resp.json()["id"]))

    assert Attachment.objects.get().filename == name
    assert any(part.get_filename() == name for part in _sent_email().walk())


@pytest.mark.usefixtures("fake_aws")
def test_an_unknown_type_is_sent_as_plain_bytes(live_key: str) -> None:
    resp = _send(live_key, _email(attachments=[_file(filename="data.qqq")]))

    assert resp.status_code == 202
    assert Attachment.objects.get().content_type == "application/octet-stream"


@pytest.mark.usefixtures("fake_aws")
def test_ten_files_of_10_mb_in_total_are_accepted(live_key: str) -> None:
    piece = MAX_ATTACHMENT_TOTAL_BYTES // 10
    files = [_file(filename=f"part-{n}.pdf", content=_b64(b"x" * piece)) for n in range(10)]

    resp = _send(live_key, _email(attachments=files))

    assert resp.status_code == 202
    assert Attachment.objects.count() == 10
    assert sum(Attachment.objects.values_list("size", flat=True)) == MAX_ATTACHMENT_TOTAL_BYTES


def test_eleven_files_are_refused(live_key: str) -> None:
    files = [_file(filename=f"part-{n}.pdf") for n in range(11)]

    resp = _send(live_key, _email(attachments=files))

    assert resp.status_code == 400
    assert "attachments" in _error_fields(resp)
    assert not Message.objects.exists()


def test_more_than_10_mb_in_total_is_refused(live_key: str) -> None:
    half = MAX_ATTACHMENT_TOTAL_BYTES // 2
    files = [
        _file(filename="a.pdf", content=_b64(b"x" * half)),
        _file(filename="b.pdf", content=_b64(b"x" * (half + 1))),
    ]

    resp = _send(live_key, _email(attachments=files))

    assert resp.status_code == 400
    assert _error_fields(resp)["attachments"] == ["Attachments together must be at most 10 MB."]
    assert not Message.objects.exists()


@pytest.mark.parametrize(
    "filename",
    ["setup.exe", "SCRIPT.JS", "invoice.pdf.exe", "run.bat", "macro.vbs", "screen.scr"],
)
def test_program_and_script_files_are_refused(live_key: str, filename: str) -> None:
    resp = _send(live_key, _email(attachments=[_file(filename=filename)]))

    assert resp.status_code == 400
    assert "cannot be sent" in json.dumps(_error_fields(resp))
    assert not Message.objects.exists()


@pytest.mark.parametrize(
    "filename",
    ["bad\r\nX-Evil: 1.pdf", 'quote".pdf', "../../etc/passwd", "folder\\file.pdf", "trailing."],
)
def test_file_names_that_could_break_the_email_are_refused(live_key: str, filename: str) -> None:
    resp = _send(live_key, _email(attachments=[_file(filename=filename)]))

    assert resp.status_code == 400
    assert not Message.objects.exists()


@pytest.mark.parametrize(
    ("change", "field"),
    [
        ({"content": "not base64!!"}, "content"),
        ({"content": ""}, "content"),
        ({"content_type": "application/pdf\r\nX-Evil: 1"}, "content_type"),
        ({"content_type": "pdf"}, "content_type"),
        ({"content_type": "multipart/mixed"}, "content_type"),
        ({"content_type": "message/rfc822"}, "content_type"),
        ({"disposition": "inline"}, "content_id"),  # inline needs a content_id
        ({"content_id": "logo"}, "content_id"),  # only inline files have one
        ({"disposition": "inline", "content_id": "lo<go>"}, "content_id"),
        ({"password": "x"}, "password"),
    ],
)
def test_bad_attachment_fields_are_refused(
    live_key: str, change: dict[str, Any], field: str
) -> None:
    resp = _send(live_key, _email(attachments=[_file(**change)]))

    assert resp.status_code == 400
    assert field in json.dumps(_error_fields(resp))
    assert not Message.objects.exists()


def test_two_inline_files_may_not_share_a_content_id(live_key: str) -> None:
    logo = {"filename": "logo.png", "content": _b64(PNG), "disposition": "inline"}
    files = [{**logo, "content_id": "logo"}, {**logo, "content_id": "logo"}]

    resp = _send(live_key, _email(attachments=files))

    assert resp.status_code == 400
    assert not Message.objects.exists()


def test_batch_sends_refuse_attachments(live_key: str) -> None:
    client = APIClient(enforce_csrf_checks=True)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {live_key}")

    resp = client.post(BATCH_URL, {"emails": [_email()]}, format="json")

    assert resp.status_code == 400
    assert _error_fields(resp)["emails"]["0"]["attachments"] == [
        "Attachments are not accepted in batch sends."
    ]
    assert not Message.objects.exists()


def test_a_request_over_18_mb_is_refused_before_it_is_read(live_key: str) -> None:
    client = APIClient(enforce_csrf_checks=True)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {live_key}")

    resp = client.post(
        SEND_URL,
        data="{}",
        content_type="application/json",
        CONTENT_LENGTH=str(services.MAX_REQUEST_BYTES + 1),
    )

    assert resp.status_code == 413


@pytest.mark.usefixtures("fake_aws")
def test_storage_down_refuses_the_send_saves_nothing_and_removes_stored_files(
    live_key: str,
) -> None:
    real_put = storage.put_object
    calls = {"n": 0}

    def _put(**kwargs: Any) -> None:
        calls["n"] += 1
        if calls["n"] == 2:
            raise storage.StorageError("EndpointConnectionError")
        real_put(**kwargs)

    files = [_file(filename="a.pdf"), _file(filename="b.pdf")]
    with mock.patch.object(storage, "put_object", side_effect=_put):
        resp = _send(live_key, _email(attachments=files))

    assert resp.status_code == 503
    assert resp.json()["code"] == "STORAGE_UNAVAILABLE"
    assert not Message.objects.exists()
    assert _stored_keys() == []


@pytest.mark.usefixtures("fake_aws")
def test_a_save_that_fails_after_storing_removes_the_files(live_key: str) -> None:
    with mock.patch.object(services, "reserve_send_quota", side_effect=RuntimeError("db")):
        resp = _send(live_key, _email())

    assert resp.status_code == 500
    assert not Message.objects.exists()
    assert _stored_keys() == []


@pytest.mark.usefixtures("fake_aws")
def test_a_retry_with_the_same_idempotency_key_stores_nothing_new(live_key: str) -> None:
    first = _send(live_key, _email(), HTTP_IDEMPOTENCY_KEY="invoice-1001")
    keys = _stored_keys()

    second = _send(live_key, _email(), HTTP_IDEMPOTENCY_KEY="invoice-1001")

    assert second.status_code == 202
    assert second.json()["id"] == first.json()["id"]
    assert Message.objects.count() == 1
    assert _stored_keys() == keys


# --- Sending ----------------------------------------------------------------------------


@pytest.fixture
def domains_allow(monkeypatch: pytest.MonkeyPatch) -> None:
    """Stand in for the Domains feature in the worker: treat the sender as verified."""
    monkeypatch.setattr(tasks, "domain_may_send", lambda **_: True)


@pytest.mark.usefixtures("fake_aws", "domains_allow")
def test_the_worker_sends_each_file_with_the_email(live_key: str) -> None:
    logo = {
        "filename": "logo.png",
        "content": _b64(PNG),
        "disposition": "inline",
        "content_id": "logo",
    }
    resp = _send(live_key, _email(attachments=[_file(), logo]))

    message = _run_worker(Message.objects.get(pk=resp.json()["id"]))

    assert message.status == Message.Status.SENT
    parsed = _sent_email()
    parts = {part.get_filename(): part for part in parsed.walk() if part.get_filename()}
    invoice, image = parts["invoice-1001.pdf"], parts["logo.png"]
    assert invoice.get_content_type() == "application/pdf"
    assert invoice.get_content_disposition() == "attachment"
    assert invoice.get_payload(decode=True) == PDF
    # The inline image sits beside the HTML, which refers to it by its content id.
    assert image.get_content_disposition() == "inline"
    assert image["Content-ID"] == "<logo>"
    assert image.get_payload(decode=True) == PNG
    related = [p for p in parsed.walk() if p.get_content_type() == "multipart/related"]
    assert len(related) == 1


@pytest.mark.usefixtures("fake_aws", "domains_allow")
def test_storage_briefly_down_at_send_time_is_retried_then_sent(live_key: str) -> None:
    resp = _send(live_key, _email())
    message = Message.objects.get(pk=resp.json()["id"])
    real_get = storage.get_object
    answers: list[Exception | None] = [storage.StorageError("down"), None]

    def _get(**kwargs: Any) -> bytes:
        answer = answers.pop(0)
        if answer is not None:
            raise answer
        return real_get(**kwargs)

    retries: list[dict[str, Any]] = []

    def _apply_async(args: list[str], kwargs: dict[str, Any], **options: Any) -> None:
        retries.append(options)
        tasks.send_message(*args, **kwargs)

    with (
        mock.patch.object(storage, "get_object", side_effect=_get),
        mock.patch.object(tasks.send_message, "apply_async", side_effect=_apply_async),
    ):
        message = _run_worker(message)

    assert [r["countdown"] for r in retries] == [5]  # the first retry waits 5 seconds
    assert message.status == Message.Status.SENT
    assert message.send_attempts == 2
    assert _sent_email().get_filename() is None  # the email itself, with its file inside
    assert any(p.get_filename() == "invoice-1001.pdf" for p in _sent_email().walk())


@pytest.mark.usefixtures("fake_aws", "domains_allow")
def test_a_missing_file_fails_the_email_without_sending_it(live_key: str) -> None:
    resp = _send(live_key, _email())
    storage.delete_objects(_stored_keys())

    message = _run_worker(Message.objects.get(pk=resp.json()["id"]))

    assert message.status == Message.Status.FAILED
    assert message.error_code == "ATTACHMENT_MISSING"
    assert not list(ses_backends[DEFAULT_ACCOUNT_ID][settings.AWS_SES_REGION].sent_messages)


# --- Retention --------------------------------------------------------------------------


@pytest.mark.usefixtures("fake_aws")
def test_erasing_an_old_body_deletes_its_files_and_keeps_their_names(live_key: str) -> None:
    old = Message.objects.get(pk=_send(live_key, _email()).json()["id"])
    recent = Message.objects.get(pk=_send(live_key, _email()).json()["id"])
    Message.objects.filter(pk=old.pk).update(created_at=timezone.now() - timedelta(days=91))

    sweeps.erase_old_bodies()

    old_file = Attachment.objects.get(message=old)
    recent_file = Attachment.objects.get(message=recent)
    assert old_file.storage_key == ""
    assert (old_file.filename, old_file.size) == ("invoice-1001.pdf", len(PDF))
    assert _stored_keys() == [recent_file.storage_key]


@pytest.mark.usefixtures("fake_aws")
def test_files_wait_for_the_next_run_when_storage_is_down(live_key: str) -> None:
    old = Message.objects.get(pk=_send(live_key, _email()).json()["id"])
    Message.objects.filter(pk=old.pk).update(created_at=timezone.now() - timedelta(days=91))

    with mock.patch.object(storage, "delete_objects", side_effect=storage.StorageError("x")):
        sweeps.erase_old_bodies()
    assert Attachment.objects.get().storage_key  # still points at its file

    assert sweeps.erase_files_of_erased_messages() == 1
    assert _stored_keys() == []


# --- Logs page --------------------------------------------------------------------------


def _detail(workspace: Any, user: Any, message: Message) -> dict[str, Any]:
    client = APIClient(enforce_csrf_checks=True)
    client.force_login(user)
    resp = client.get(f"/api/workspaces/{workspace.id}/messages/{message.id}")
    assert resp.status_code == 200
    body: dict[str, Any] = resp.json()
    return body


def _message_with_file(workspace: Any) -> Message:
    message: Message = Message.objects.create(
        workspace=workspace,
        from_email="billing@addispay.et",
        to=["abebe@example.com"],
        subject="Your invoice",
        text="Invoice attached.",
    )
    Attachment.objects.create(
        workspace=workspace,
        message=message,
        position=0,
        filename="invoice-Abebe.pdf",
        content_type="application/pdf",
        size=1234,
        storage_key="attachments/x/y/0",
    )
    return message


def test_builders_see_file_names_and_sizes_never_the_bytes(
    workspace: Any, make_member: Callable[..., Any]
) -> None:
    message = _message_with_file(workspace)

    body = _detail(workspace, make_member(workspace, role="DEVELOPER"), message)

    assert body["attachments"] == [
        {
            "filename": "invoice-Abebe.pdf",
            "content_type": "application/pdf",
            "size": 1234,
            "disposition": "attachment",
            "erased": False,
        }
    ]
    assert "storage_key" not in json.dumps(body)


def test_viewers_do_not_see_file_names(workspace: Any, make_member: Callable[..., Any]) -> None:
    message = _message_with_file(workspace)

    body = _detail(workspace, make_member(workspace, role="VIEWER"), message)

    assert body["attachments"] is None
