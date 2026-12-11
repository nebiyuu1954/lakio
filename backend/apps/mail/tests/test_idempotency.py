"""`Idempotency-Key` on `POST /v1/emails` (ADR-0020, docs/features/mail/idempotency.md)."""

from __future__ import annotations

import threading
from collections.abc import Callable
from datetime import timedelta
from typing import Any
from unittest import mock

import pytest
from django.db import connection, transaction
from django.utils import timezone
from rest_framework.test import APIClient

from apps.billing.facade import reserve_send_quota
from apps.mail.features.sending import idempotency, services
from apps.mail.models import IdempotencyKey, Message

SEND_URL = "/v1/emails"
VALID_EMAIL: dict[str, Any] = {
    "from": "AddisPay <otp@addispay.et>",
    "to": ["abebe@example.com"],
    "subject": "Your receipt",
    "html": "<p>Order 1042</p>",
    "text": "Order 1042",
}


def _send(raw_key: str, key: str | None, body: dict[str, Any] | None = None) -> Any:
    client = APIClient(enforce_csrf_checks=True)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {raw_key}")
    headers: dict[str, Any] = {} if key is None else {"HTTP_IDEMPOTENCY_KEY": key}
    return client.post(SEND_URL, body or VALID_EMAIL, format="json", **headers)


@pytest.fixture
def live_key(make_workspace: Callable[..., Any], make_api_key: Callable[..., Any]) -> str:
    raw, _ = make_api_key(make_workspace())
    return str(raw)


@pytest.mark.django_db
def test_first_request_saves_message_key_and_one_job(
    live_key: str, django_capture_on_commit_callbacks: Any
) -> None:
    with django_capture_on_commit_callbacks(execute=False) as callbacks:
        resp = _send(live_key, "order-1042")

    assert resp.status_code == 202
    assert idempotency.REPLAYED_HEADER not in resp.headers
    record = IdempotencyKey.objects.get(key="order-1042")
    assert str(record.message_id) == resp.json()["id"]
    assert record.response_status_code == 202
    assert record.response_body == resp.json()
    assert record.expires_at > timezone.now() + timedelta(hours=23)
    assert len(callbacks) == 1


@pytest.mark.django_db
def test_retry_replays_first_answer_and_sends_nothing(
    live_key: str, django_capture_on_commit_callbacks: Any
) -> None:
    first = _send(live_key, "order-1042")

    with django_capture_on_commit_callbacks(execute=False) as callbacks:
        retry = _send(live_key, "order-1042")

    assert retry.status_code == 202
    assert retry.json() == first.json()
    assert retry.headers[idempotency.REPLAYED_HEADER] == "true"
    assert Message.objects.count() == 1
    assert IdempotencyKey.objects.count() == 1
    assert callbacks == []


@pytest.mark.django_db
def test_field_order_does_not_change_the_request(live_key: str) -> None:
    first = _send(live_key, "order-1042")
    reordered = dict(reversed(list(VALID_EMAIL.items())))

    retry = _send(live_key, "order-1042", reordered)

    assert retry.status_code == 202
    assert retry.json()["id"] == first.json()["id"]
    assert Message.objects.count() == 1


@pytest.mark.django_db
def test_same_key_with_different_body_is_refused(
    live_key: str, django_capture_on_commit_callbacks: Any
) -> None:
    _send(live_key, "order-1042")

    with django_capture_on_commit_callbacks(execute=False) as callbacks:
        resp = _send(live_key, "order-1042", {**VALID_EMAIL, "subject": "Another email"})

    assert resp.status_code == 422
    assert resp.json()["code"] == "IDEMPOTENCY_KEY_MISMATCH"
    assert Message.objects.count() == 1
    assert callbacks == []


@pytest.mark.django_db
def test_expired_key_counts_as_new(live_key: str) -> None:
    first = _send(live_key, "order-1042")
    IdempotencyKey.objects.update(expires_at=timezone.now() - timedelta(seconds=1))

    again = _send(live_key, "order-1042")

    assert again.status_code == 202
    assert idempotency.REPLAYED_HEADER not in again.headers
    assert again.json()["id"] != first.json()["id"]
    assert Message.objects.count() == 2
    assert IdempotencyKey.objects.count() == 1


@pytest.mark.django_db
def test_expired_key_accepts_a_different_body(live_key: str) -> None:
    _send(live_key, "order-1042")
    IdempotencyKey.objects.update(expires_at=timezone.now() - timedelta(seconds=1))

    resp = _send(live_key, "order-1042", {**VALID_EMAIL, "subject": "Another email"})

    assert resp.status_code == 202
    assert Message.objects.count() == 2


@pytest.mark.django_db
def test_refused_request_does_not_use_up_the_key(live_key: str) -> None:
    bad = _send(live_key, "order-1042", {**VALID_EMAIL, "subject": ""})
    assert bad.status_code == 400

    wrong_domain = _send(live_key, "order-1042", {**VALID_EMAIL, "from": "otp@other.et"})
    assert wrong_domain.status_code == 403
    assert IdempotencyKey.objects.count() == 0

    fixed = _send(live_key, "order-1042")
    assert fixed.status_code == 202
    assert Message.objects.count() == 1


@pytest.mark.django_db
def test_failure_after_claim_remembers_nothing(live_key: str) -> None:
    with mock.patch.object(services, "reserve_send_quota", side_effect=RuntimeError("boom")):
        crashed = _send(live_key, "order-1042")

    assert crashed.status_code == 500
    assert IdempotencyKey.objects.count() == 0
    assert Message.objects.count() == 0
    assert _send(live_key, "order-1042").status_code == 202


@pytest.mark.django_db
def test_two_workspaces_use_the_same_key_independently(
    make_workspace: Callable[..., Any], make_api_key: Callable[..., Any]
) -> None:
    raw_a, _ = make_api_key(make_workspace())
    workspace_b = make_workspace(sending_domain="kebele.et")
    raw_b, _ = make_api_key(workspace_b)

    resp_a = _send(raw_a, "order-1042")
    resp_b = _send(raw_b, "order-1042", {**VALID_EMAIL, "from": "hi@kebele.et"})

    assert resp_a.status_code == 202
    assert resp_b.status_code == 202
    assert idempotency.REPLAYED_HEADER not in resp_b.headers
    assert resp_a.json()["id"] != resp_b.json()["id"]
    assert IdempotencyKey.objects.for_workspace(workspace_b).count() == 1


@pytest.mark.django_db
@pytest.mark.parametrize("bad_key", ["", "x" * 256, "naïve-key", "tab\there"])
def test_malformed_key_is_refused(live_key: str, bad_key: str) -> None:
    resp = _send(live_key, bad_key)

    assert resp.status_code == 400
    assert resp.json()["code"] == "VALIDATION_ERROR"
    assert idempotency.HEADER in resp.json()["details"]
    assert Message.objects.count() == 0


@pytest.mark.django_db
def test_longest_allowed_key_is_accepted(live_key: str) -> None:
    assert _send(live_key, "k" * 255).status_code == 202


@pytest.mark.django_db
def test_without_header_nothing_is_remembered(live_key: str) -> None:
    first = _send(live_key, None)
    second = _send(live_key, None)

    assert first.status_code == second.status_code == 202
    assert first.json()["id"] != second.json()["id"]
    assert IdempotencyKey.objects.count() == 0


def test_fingerprint_ignores_field_order_but_not_values() -> None:
    a = idempotency.fingerprint(method="post", path="/v1/emails", data={"a": 1, "b": "ሰላም"})
    b = idempotency.fingerprint(method="POST", path="/v1/emails", data={"b": "ሰላም", "a": 1})
    c = idempotency.fingerprint(method="POST", path="/v1/emails", data={"a": 2, "b": "ሰላም"})
    d = idempotency.fingerprint(method="POST", path="/v1/other", data={"a": 1, "b": "ሰላም"})

    assert a == b
    assert len({a, c, d}) == 3


# Concurrency: these need real commits, so they run outside the per-test transaction.


def _in_thread(target: Callable[[], Any]) -> tuple[threading.Thread, dict[str, Any]]:
    result: dict[str, Any] = {}

    def run() -> None:
        try:
            result["value"] = target()
        except BaseException as exc:  # surfaced by the test
            result["error"] = exc
        finally:
            connection.close()

    thread = threading.Thread(target=run)
    thread.start()
    return thread, result


@pytest.mark.django_db(transaction=True)
def test_two_identical_requests_at_once_send_exactly_one(live_key: str) -> None:
    inside = threading.Event()
    real_reserve = reserve_send_quota

    def slow_reserve(**kwargs: Any) -> Any:
        inside.set()
        threading.Event().wait(0.5)  # hold the first request open mid-save
        return real_reserve(**kwargs)

    with (
        mock.patch.object(services, "enqueue_send") as enqueue,
        mock.patch.object(services, "reserve_send_quota", side_effect=slow_reserve),
    ):
        thread, first = _in_thread(lambda: _send(live_key, "order-1042"))
        assert inside.wait(5)
        # The first request has claimed the key but not committed: this one must wait.
        second = _send(live_key, "order-1042")
        thread.join(10)

    assert "error" not in first
    assert first["value"].status_code == 202
    assert second.status_code == 202
    assert second.headers[idempotency.REPLAYED_HEADER] == "true"
    assert second.json()["id"] == first["value"].json()["id"]
    assert Message.objects.count() == 1
    assert enqueue.call_count == 1


@pytest.mark.django_db(transaction=True)
def test_retry_gives_up_while_first_request_is_stuck(
    make_workspace: Callable[..., Any], make_api_key: Callable[..., Any]
) -> None:
    workspace = make_workspace()
    live_key, _ = make_api_key(workspace)
    workspace_id = workspace.id
    claimed = threading.Event()
    release = threading.Event()

    def hold_claim() -> None:
        with transaction.atomic():
            IdempotencyKey.objects.create(
                workspace_id=workspace_id,
                key="order-1042",
                request_fingerprint="x" * 64,
                expires_at=timezone.now() + idempotency.KEY_TTL,
            )
            claimed.set()
            release.wait(10)
            transaction.set_rollback(True)

    thread, held = _in_thread(hold_claim)
    try:
        assert claimed.wait(5)
        with (
            mock.patch.object(idempotency, "LOCK_WAIT", "200ms"),
            mock.patch.object(services, "enqueue_send"),
        ):
            resp = _send(live_key, "order-1042")
    finally:
        release.set()
        thread.join(10)

    assert "error" not in held
    assert resp.status_code == 409
    assert resp.json()["code"] == "IDEMPOTENCY_REQUEST_IN_PROGRESS"
    assert Message.objects.count() == 0
