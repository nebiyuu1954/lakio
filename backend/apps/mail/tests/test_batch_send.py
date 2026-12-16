"""`POST /v1/emails/batch` (docs/features/mail/batch-send.md, EM-10)."""

from __future__ import annotations

import json
from collections.abc import Callable
from typing import Any
from unittest import mock

import pytest
from rest_framework.test import APIClient

from apps.mail.features.sending import services
from apps.mail.features.sending.services import MAX_BATCH_REQUEST_BYTES
from apps.mail.models import IdempotencyKey, Message, Suppression

pytestmark = pytest.mark.django_db

BATCH_URL = "/v1/emails/batch"


def _email(number: int, **changes: Any) -> dict[str, Any]:
    return {
        "from": "AddisPay <otp@addispay.et>",
        "to": [f"customer{number}@example.com"],
        "subject": f"Receipt #{number}",
        "text": f"Thank you for order {number}.",
        **changes,
    }


def _client(raw_key: str, **headers: str) -> APIClient:
    client = APIClient(enforce_csrf_checks=True)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {raw_key}", **headers)
    return client


def _batch(raw_key: str, emails: list[dict[str, Any]], **headers: str) -> Any:
    return _client(raw_key, **headers).post(BATCH_URL, {"emails": emails}, format="json")


@pytest.fixture
def workspace(make_workspace: Callable[..., Any]) -> Any:
    return make_workspace()


@pytest.fixture
def live_key(workspace: Any, make_api_key: Callable[..., Any]) -> str:
    raw, _ = make_api_key(workspace)
    return str(raw)


def test_a_batch_saves_every_email_in_order_and_queues_each_after_commit(
    live_key: str, workspace: Any, django_capture_on_commit_callbacks: Any
) -> None:
    emails = [_email(n) for n in range(3)]

    with mock.patch.object(services, "enqueue_send") as enqueue:
        with django_capture_on_commit_callbacks(execute=False) as callbacks:
            resp = _batch(live_key, emails)
        enqueue.assert_not_called()  # nothing is queued before the save commits
        assert len(callbacks) == 3
        for callback in callbacks:
            callback()

    assert resp.status_code == 202
    data = resp.json()["data"]
    assert [row["status"] for row in data] == ["queued"] * 3
    saved = [Message.objects.get(pk=row["id"]) for row in data]
    assert [m.subject for m in saved] == ["Receipt #0", "Receipt #1", "Receipt #2"]
    assert all(m.workspace_id == workspace.id for m in saved)
    assert [c.args[0].id for c in enqueue.call_args_list] == [m.id for m in saved]


def test_quota_is_reserved_for_every_recipient_of_every_email(live_key: str) -> None:
    emails = [_email(0), _email(1, to=["a@example.com", "b@example.com"])]

    with mock.patch.object(services, "reserve_send_quota") as reserve:
        resp = _batch(live_key, emails)

    assert resp.status_code == 202
    assert [c.kwargs["units"] for c in reserve.call_args_list] == [1, 2]


def test_one_invalid_email_refuses_the_whole_batch_naming_each_position(
    live_key: str,
) -> None:
    emails = [_email(0), _email(1, to=["not-an-address"]), _email(2), _email(3, subject="")]

    resp = _batch(live_key, emails)

    assert resp.status_code == 400
    body = resp.json()
    assert body["code"] == "VALIDATION_ERROR"
    problems = body["details"]["emails"]
    assert sorted(problems) == ["1", "3"]
    assert "to" in problems["1"] and "subject" in problems["3"]
    assert not Message.objects.exists()


def test_an_unverified_sender_domain_refuses_the_whole_batch(live_key: str) -> None:
    emails = [_email(0), _email(1, **{"from": "news@unknown.et"})]

    resp = _batch(live_key, emails)

    assert resp.status_code == 403
    assert resp.json()["code"] == "DOMAIN_NOT_VERIFIED"
    assert resp.json()["details"] == {"emails": {"1": "unknown.et"}}
    assert not Message.objects.exists()


def test_a_blocked_address_refuses_the_whole_batch_naming_its_email(
    live_key: str, workspace: Any
) -> None:
    Suppression.objects.create(workspace=workspace, email="customer2@example.com", reason="bounce")
    emails = [_email(0), _email(1), _email(2, to=["Customer2@Example.com"])]

    resp = _batch(live_key, emails)

    assert resp.status_code == 422
    assert resp.json()["code"] == "RECIPIENT_SUPPRESSED"
    assert resp.json()["details"]["suppressed"] == [
        {"index": 2, "email": "Customer2@Example.com", "reason": "bounce"}
    ]
    assert not Message.objects.exists()


def test_another_workspaces_block_does_not_stop_this_batch(
    live_key: str, make_workspace: Callable[..., Any]
) -> None:
    other = make_workspace(sending_domain=None)
    Suppression.objects.create(workspace=other, email="customer0@example.com", reason="bounce")

    assert _batch(live_key, [_email(0)]).status_code == 202


def test_a_failure_while_saving_saves_nothing(live_key: str) -> None:
    calls = {"n": 0}

    def _reserve(**kwargs: Any) -> None:
        calls["n"] += 1
        if calls["n"] == 2:
            raise RuntimeError("quota store down")

    with mock.patch.object(services, "reserve_send_quota", _reserve):
        resp = _batch(live_key, [_email(0), _email(1), _email(2)])

    assert resp.status_code == 500
    assert not Message.objects.exists()


@pytest.mark.parametrize(
    ("body", "field"),
    [
        ({"emails": []}, "emails"),
        ({}, "emails"),
        ({"emails": "nope"}, "emails"),
        ({"emails": [_email(0)], "extra": 1}, "extra"),
    ],
    ids=["empty", "missing", "not-a-list", "unknown-field"],
)
def test_badly_shaped_batches_are_refused(live_key: str, body: dict[str, Any], field: str) -> None:
    resp = _client(live_key).post(BATCH_URL, body, format="json")

    assert resp.status_code == 400
    assert field in resp.json()["details"]


def test_one_hundred_emails_are_allowed_and_one_hundred_and_one_are_not(live_key: str) -> None:
    assert _batch(live_key, [_email(n) for n in range(100)]).status_code == 202

    resp = _batch(live_key, [_email(n) for n in range(101)])

    assert resp.status_code == 400
    assert Message.objects.count() == 100


def test_each_email_keeps_the_single_send_body_limit(live_key: str) -> None:
    resp = _batch(live_key, [_email(0, text="x" * (1024 * 1024 + 1))])

    assert resp.status_code == 400
    assert "0" in resp.json()["details"]["emails"]


def test_a_request_over_10_mb_is_refused_before_it_is_read(live_key: str) -> None:
    payload = json.dumps({"emails": [_email(0, text="x" * MAX_BATCH_REQUEST_BYTES)]})

    resp = _client(live_key).post(BATCH_URL, payload, content_type="application/json")

    assert resp.status_code == 413
    assert resp.json()["code"] == "REQUEST_TOO_LARGE"
    assert not Message.objects.exists()


def test_the_same_key_rules_as_a_single_send(
    make_workspace: Callable[..., Any], make_api_key: Callable[..., Any]
) -> None:
    raw_test, _ = make_api_key(make_workspace(sending_domain=None), environment="TEST")
    raw_readonly, _ = make_api_key(make_workspace(sending_domain=None), scopes=["read_only"])
    raw_sandbox, _ = make_api_key(make_workspace(sending_domain=None, status="SANDBOX"))

    assert _batch(raw_test, [_email(0)]).json()["code"] == "TEST_KEY_NOT_SUPPORTED_YET"
    assert _batch(raw_readonly, [_email(0)]).json()["code"] == "INSUFFICIENT_SCOPE"
    assert _batch(raw_sandbox, [_email(0)]).json()["code"] == "WORKSPACE_NOT_ACTIVE"
    assert APIClient().post(BATCH_URL, {"emails": [_email(0)]}, format="json").status_code == 401


def test_one_idempotency_key_covers_the_whole_batch(live_key: str) -> None:
    emails = [_email(0), _email(1)]

    first = _batch(live_key, emails, HTTP_IDEMPOTENCY_KEY="batch-42")
    again = _batch(live_key, emails, HTTP_IDEMPOTENCY_KEY="batch-42")
    changed = _batch(live_key, [_email(0)], HTTP_IDEMPOTENCY_KEY="batch-42")

    assert first.status_code == again.status_code == 202
    assert again.json() == first.json()
    assert again.headers["Idempotent-Replayed"] == "true"
    assert Message.objects.count() == 2
    assert changed.status_code == 422
    assert changed.json()["code"] == "IDEMPOTENCY_KEY_MISMATCH"


def test_a_refused_batch_does_not_use_up_its_key(live_key: str, workspace: Any) -> None:
    Suppression.objects.create(workspace=workspace, email="customer1@example.com", reason="manual")
    emails = [_email(0), _email(1)]

    assert _batch(live_key, emails, HTTP_IDEMPOTENCY_KEY="k-1").status_code == 422
    assert not IdempotencyKey.objects.exists()


def test_single_send_and_status_check_still_work_beside_the_batch_route(live_key: str) -> None:
    sent = _client(live_key).post("/v1/emails", _email(0), format="json")
    assert sent.status_code == 202

    status_check = _client(live_key).get(f"/v1/emails/{sent.json()['id']}")
    assert status_check.status_code == 200
    assert _client(live_key).get(BATCH_URL).status_code == 405


def test_a_large_batch_under_10_mb_is_accepted(live_key: str) -> None:
    # Each email carries about 60 KB of text, about 6 MB in all: over Django's usual
    # 2.5 MB request cap, which must not apply to the send endpoints (ADR-0027).
    body = "Thank you for your order. " * 2400
    emails = [_email(n, text=body) for n in range(100)]

    resp = _batch(live_key, emails)

    assert resp.status_code == 202
    assert Message.objects.count() == 100
