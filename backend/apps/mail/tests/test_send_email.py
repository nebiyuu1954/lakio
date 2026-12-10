"""`POST /v1/emails` and `GET /v1/emails/{id}` (docs/features/mail/send-email.md)."""

from __future__ import annotations

import json
import uuid
from collections.abc import Callable
from typing import Any

import pytest
from rest_framework.test import APIClient

from apps.mail.features.sending.serializers import MAX_BODY_BYTES
from apps.mail.features.sending.services import MAX_REQUEST_BYTES
from apps.mail.models import Message

pytestmark = pytest.mark.django_db

SEND_URL = "/v1/emails"
VALID_EMAIL: dict[str, Any] = {
    "from": "AddisPay <otp@addispay.et>",
    "to": ["abebe@example.com"],
    "subject": "Your login code",
    "html": "<p>Your code is <b>482913</b></p>",
    "text": "Your code is 482913",
    "reply_to": "support@addispay.et",
}


def _client(raw_key: str | None) -> APIClient:
    client = APIClient(enforce_csrf_checks=True)
    if raw_key:
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {raw_key}")
    return client


def _send(raw_key: str | None, **changes: Any) -> Any:
    body = {**VALID_EMAIL, **changes}
    body = {name: value for name, value in body.items() if value is not None}
    return _client(raw_key).post(SEND_URL, body, format="json")


@pytest.fixture
def live_key(make_workspace: Callable[..., Any], make_api_key: Callable[..., Any]) -> str:
    raw, _ = make_api_key(make_workspace())
    return str(raw)


def test_valid_send_saves_one_queued_message(
    make_workspace: Callable[..., Any], make_api_key: Callable[..., Any]
) -> None:
    workspace = make_workspace()
    raw, key = make_api_key(workspace)

    resp = _send(raw)

    assert resp.status_code == 202
    body = resp.json()
    assert body["status"] == "queued"
    message = Message.objects.get(pk=body["id"])
    assert message.workspace_id == workspace.id
    assert message.api_key_id == key.id
    assert message.status == Message.Status.QUEUED
    assert message.stream == Message.Stream.TRANSACTIONAL
    assert (message.from_name, message.from_email) == ("AddisPay", "otp@addispay.et")
    assert message.to == ["abebe@example.com"]
    assert message.reply_to == "support@addispay.et"
    assert message.html == VALID_EMAIL["html"]
    assert message.text == VALID_EMAIL["text"]


def test_single_recipient_string_and_full_access_key_are_accepted(
    make_workspace: Callable[..., Any], make_api_key: Callable[..., Any]
) -> None:
    raw, _ = make_api_key(make_workspace(), scopes=["full_access"])

    resp = _send(raw, to="abebe@example.com", html=None, reply_to=None)

    assert resp.status_code == 202
    message = Message.objects.get(pk=resp.json()["id"])
    assert message.to == ["abebe@example.com"]
    assert message.html == ""
    assert message.reply_to == ""


@pytest.mark.parametrize(
    ("status", "code"),
    [
        ("SANDBOX", "WORKSPACE_NOT_ACTIVE"),
        ("PENDING_REVIEW", "WORKSPACE_NOT_ACTIVE"),
        ("SUSPENDED", "WORKSPACE_DISABLED"),
        ("ARCHIVED", "WORKSPACE_DISABLED"),
    ],
)
def test_workspace_must_be_active(
    make_workspace: Callable[..., Any],
    make_api_key: Callable[..., Any],
    status: str,
    code: str,
) -> None:
    raw, _ = make_api_key(make_workspace(status=status))

    resp = _send(raw)

    assert resp.status_code == 403
    assert resp.json()["code"] == code
    assert not Message.objects.exists()


def test_test_key_is_refused_until_sandbox_inbox(
    make_workspace: Callable[..., Any], make_api_key: Callable[..., Any]
) -> None:
    raw, _ = make_api_key(make_workspace(), environment="TEST")

    resp = _send(raw)

    assert resp.status_code == 403
    assert resp.json()["code"] == "TEST_KEY_NOT_SUPPORTED_YET"
    assert not Message.objects.exists()


def test_key_without_sending_scope_is_refused(
    make_workspace: Callable[..., Any], make_api_key: Callable[..., Any]
) -> None:
    raw, _ = make_api_key(make_workspace(), scopes=[])

    resp = _send(raw)

    assert resp.status_code == 403
    assert resp.json()["code"] == "INSUFFICIENT_SCOPE"
    assert not Message.objects.exists()


@pytest.mark.parametrize("raw", [None, "lk_live_doesnotexist"])
def test_missing_or_unknown_key_is_401(raw: str | None) -> None:
    resp = _send(raw)
    assert resp.status_code == 401
    assert not Message.objects.exists()


@pytest.mark.parametrize("transport", ["ses", "mailpit"])
def test_domain_not_added_to_the_workspace_is_refused(
    settings: Any,
    make_workspace: Callable[..., Any],
    make_api_key: Callable[..., Any],
    transport: str,
) -> None:
    # Local stand-in mode no longer lets any domain send (Domains replaced IN-8's rule).
    settings.MAIL_TRANSPORT = transport
    raw, _ = make_api_key(make_workspace(sending_domain=None))

    resp = _send(raw)

    assert resp.status_code == 403
    assert resp.json()["code"] == "DOMAIN_NOT_VERIFIED"
    assert not Message.objects.exists()


@pytest.mark.parametrize(
    ("changes", "field"),
    [
        ({"from": "otp@addispay.et\r\nBcc: victim@example.com"}, "from"),
        ({"to": ["abebe@example.com\nBcc: victim@example.com"]}, "to"),
        ({"subject": "Hello\r\nBcc: victim@example.com"}, "subject"),
        ({"reply_to": "support@addispay.et\nBcc: victim@example.com"}, "reply_to"),
    ],
    ids=["from", "to", "subject", "reply_to"],
)
def test_line_breaks_in_header_fields_are_refused(
    live_key: str, changes: dict[str, Any], field: str
) -> None:
    resp = _send(live_key, **changes)

    assert resp.status_code == 400
    body = resp.json()
    assert body["code"] == "VALIDATION_ERROR"
    assert field in body["details"]
    assert not Message.objects.exists()


@pytest.mark.parametrize(
    ("changes", "field"),
    [
        ({"from": None}, "from"),
        ({"from": "not-an-address"}, "from"),
        ({"from": "a@addispay.et, b@addispay.et"}, "from"),
        ({"to": None}, "to"),
        ({"to": []}, "to"),
        ({"to": [f"user{i}@example.com" for i in range(51)]}, "to"),
        ({"to": ["abebe@example.com", "nope"]}, "to"),
        ({"subject": None}, "subject"),
        ({"subject": "   "}, "subject"),
        ({"subject": "x" * 999}, "subject"),
        ({"html": None, "text": None}, "non_field_errors"),
        ({"html": "", "text": ""}, "non_field_errors"),
        ({"html": "x" * MAX_BODY_BYTES, "text": "y"}, "non_field_errors"),
        ({"reply_to": "nope"}, "reply_to"),
        ({"cc": "boss@example.com"}, "cc"),
    ],
)
def test_invalid_requests_are_refused(live_key: str, changes: dict[str, Any], field: str) -> None:
    resp = _send(live_key, **changes)

    assert resp.status_code == 400
    body = resp.json()
    assert body["code"] == "VALIDATION_ERROR"
    assert field in body["details"]
    assert not Message.objects.exists()


def test_fifty_recipients_and_one_megabyte_are_allowed(live_key: str) -> None:
    resp = _send(
        live_key,
        to=[f"user{i}@example.com" for i in range(50)],
        html="x" * (MAX_BODY_BYTES - 1),
        text="y",
    )
    assert resp.status_code == 202


def test_one_megabyte_of_amharic_is_allowed_even_when_escaped(live_key: str) -> None:
    # One Amharic letter is 3 bytes in UTF-8 and 6 characters as a JSON escape.
    letters = (MAX_BODY_BYTES - 3) // 3
    payload = json.dumps(
        {
            "from": "AddisPay <otp@addispay.et>",
            "to": "abebe@example.com",
            "subject": "Hello",
            "text": "\u1230" * letters,
        },
        ensure_ascii=True,
    )
    assert len(payload) > MAX_BODY_BYTES * 2

    resp = _client(live_key).post(SEND_URL, payload, content_type="application/json")

    assert resp.status_code == 202


def test_an_oversized_request_is_refused_before_it_is_read(live_key: str) -> None:
    payload = json.dumps({"html": "x" * (MAX_REQUEST_BYTES + 1)})

    resp = _client(live_key).post(SEND_URL, payload, content_type="application/json")

    assert resp.status_code == 413
    assert resp.json()["code"] == "REQUEST_TOO_LARGE"
    assert not Message.objects.exists()


def test_status_check_returns_metadata_but_never_the_body(live_key: str) -> None:
    message_id = _send(live_key).json()["id"]

    resp = _client(live_key).get(f"{SEND_URL}/{message_id}")

    assert resp.status_code == 200
    body = resp.json()
    assert body["id"] == message_id
    assert body["status"] == "queued"
    assert body["from"] == "AddisPay <otp@addispay.et>"
    assert body["to"] == ["abebe@example.com"]
    assert body["subject"] == "Your login code"
    assert body["sent_at"] is None
    assert body["error"] is None
    assert "html" not in body
    assert "text" not in body
    assert "482913" not in resp.content.decode()


def test_status_check_shows_a_failure(live_key: str) -> None:
    message_id = _send(live_key).json()["id"]
    Message.objects.filter(pk=message_id).update(
        status=Message.Status.FAILED,
        error_code="SES_REJECTED",
        error_message="Email address is not verified.",
    )

    body = _client(live_key).get(f"{SEND_URL}/{message_id}").json()

    assert body["status"] == "failed"
    assert body["error"] == {
        "code": "SES_REJECTED",
        "message": "Email address is not verified.",
    }


def test_status_check_is_scoped_to_the_keys_workspace(
    make_workspace: Callable[..., Any], make_api_key: Callable[..., Any]
) -> None:
    raw_a, _ = make_api_key(make_workspace(name="A"))
    raw_b, _ = make_api_key(make_workspace(name="B"))
    message_id = _send(raw_a).json()["id"]

    resp = _client(raw_b).get(f"{SEND_URL}/{message_id}")

    assert resp.status_code == 404
    assert resp.json()["code"] == "NOT_FOUND"


@pytest.mark.parametrize("message_id", [str(uuid.uuid4()), "not-a-uuid"])
def test_unknown_message_is_404(live_key: str, message_id: str) -> None:
    resp = _client(live_key).get(f"{SEND_URL}/{message_id}")

    assert resp.status_code == 404
    assert resp.json()["code"] == "NOT_FOUND"


def test_status_check_refuses_test_keys(
    make_workspace: Callable[..., Any], make_api_key: Callable[..., Any]
) -> None:
    raw, _ = make_api_key(make_workspace(), environment="TEST")

    resp = _client(raw).get(f"{SEND_URL}/{uuid.uuid4()}")

    assert resp.status_code == 403
    assert resp.json()["code"] == "TEST_KEY_NOT_SUPPORTED_YET"


def test_suspended_workspace_can_still_read_its_messages(
    make_workspace: Callable[..., Any], make_api_key: Callable[..., Any]
) -> None:
    workspace = make_workspace()
    raw, _ = make_api_key(workspace)
    message_id = _send(raw).json()["id"]
    workspace.status = "SUSPENDED"
    workspace.save(update_fields=["status"])

    resp = _client(raw).get(f"{SEND_URL}/{message_id}")

    assert resp.status_code == 200
