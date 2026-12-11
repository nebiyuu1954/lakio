"""The per-workspace suppression list (ADR-0023, docs/features/mail/suppressions.md)."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any
from unittest import mock

import pytest
from rest_framework.test import APIClient

from apps.mail.features.sending import tasks
from apps.mail.features.sns_feedback import services as feedback
from apps.mail.features.suppressions import services
from apps.mail.models import IdempotencyKey, Message, Suppression
from apps.mail.tests.test_ses_feedback import _apply as apply_report
from apps.mail.tests.test_ses_feedback import (
    _envelope,
    _post,
    amazon,  # noqa: F401  (signs and serves the test Amazon certificate)
    bounce_event,
    complaint_event,
)

pytestmark = pytest.mark.django_db

R = Suppression.Reason
VALID_EMAIL: dict[str, Any] = {
    "from": "AddisPay <otp@addispay.et>",
    "to": ["abebe@example.com"],
    "subject": "Your code",
    "text": "Your code is 482913",
}


@pytest.fixture
def workspace(make_workspace: Callable[..., Any]) -> Any:
    return make_workspace()


@pytest.fixture
def live_key(workspace: Any, make_api_key: Callable[..., Any]) -> str:
    raw, _ = make_api_key(workspace)
    return str(raw)


def _send(raw_key: str, **changes: Any) -> Any:
    client = APIClient(enforce_csrf_checks=True)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {raw_key}")
    return client.post("/v1/emails", {**VALID_EMAIL, **changes}, format="json")


def _message(workspace: Any, to: list[str] | None = None, **fields: Any) -> Message:
    message: Message = Message.objects.create(
        workspace=workspace,
        from_email="otp@addispay.et",
        to=to or ["abebe@example.com"],
        subject="Your code",
        text="Your code",
        status=fields.pop("status", Message.Status.SENT),
        ses_message_id=fields.pop("ses_message_id", "0102-ses-1"),
    )
    return message


def _block(workspace: Any, email: str = "abebe@example.com", reason: str = R.BOUNCE) -> Suppression:
    suppression: Suppression = Suppression.objects.create(
        workspace=workspace, email=email, reason=reason
    )
    return suppression


def _dashboard(user: Any) -> APIClient:
    client = APIClient(enforce_csrf_checks=True)
    client.force_login(user)
    client.get("/api/auth/csrf")
    client.credentials(HTTP_X_CSRFTOKEN=client.cookies["csrftoken"].value)
    return client


def _url(workspace: Any, suppression_id: Any = None) -> str:
    url = f"/api/workspaces/{workspace.id}/suppressions"
    return url if suppression_id is None else f"{url}/{suppression_id}"


# --- Fed by Amazon's reports -------------------------------------------------------


def test_hard_bounce_blocks_the_address_with_amazons_reason(workspace: Any) -> None:
    message = _message(workspace)

    apply_report(bounce_event(message, "abebe@example.com"))

    suppression = Suppression.objects.for_workspace(workspace).get()
    assert suppression.email == "abebe@example.com"
    assert suppression.reason == R.BOUNCE
    assert suppression.message_id == message.id
    assert suppression.detail["diagnostic_code"] == "smtp; 550 5.1.1 user unknown"


def test_complaint_blocks_the_address(workspace: Any) -> None:
    message = _message(workspace)

    apply_report(complaint_event(message, "abebe@example.com"))

    assert Suppression.objects.for_workspace(workspace).get().reason == R.COMPLAINT


def test_soft_bounce_does_not_block(workspace: Any) -> None:
    apply_report(bounce_event(_message(workspace), "abebe@example.com", "Transient"))

    assert Suppression.objects.count() == 0


def test_only_the_bounced_address_is_blocked(workspace: Any) -> None:
    message = _message(workspace, to=["abebe@example.com", "sara@example.com"])

    apply_report(bounce_event(message, "sara@example.com"))

    assert list(Suppression.objects.values_list("email", flat=True)) == ["sara@example.com"]


@pytest.mark.parametrize(
    ("first", "then", "final"),
    [
        (R.BOUNCE, R.COMPLAINT, R.COMPLAINT),
        (R.COMPLAINT, R.BOUNCE, R.COMPLAINT),
        (R.MANUAL, R.BOUNCE, R.BOUNCE),
        (R.BOUNCE, R.BOUNCE, R.BOUNCE),
    ],
)
def test_stronger_reason_wins(workspace: Any, first: str, then: str, final: str) -> None:
    message = _message(workspace)
    for reason in (first, then):
        services.record_from_feedback(
            workspace_id=workspace.id,
            email="Abebe@Example.com",
            reason=reason,
            message_id=message.id,
            detail={},
        )

    suppression = Suppression.objects.for_workspace(workspace).get()
    assert suppression.reason == final
    assert suppression.email == "abebe@example.com"


def test_simulator_bounce_blocks_like_a_real_one(workspace: Any) -> None:
    message = _message(workspace, to=["bounce@simulator.amazonses.com"])

    apply_report(bounce_event(message, "bounce@simulator.amazonses.com"))

    assert Suppression.objects.for_workspace(workspace).get().reason == R.BOUNCE


def test_a_bounce_never_blocks_another_workspace(
    workspace: Any, make_workspace: Callable[..., Any]
) -> None:
    other = make_workspace(sending_domain=None)

    apply_report(bounce_event(_message(workspace), "abebe@example.com"))

    assert Suppression.objects.for_workspace(other).count() == 0


# --- Sending -----------------------------------------------------------------------


def test_send_to_a_blocked_address_is_refused_and_names_it(workspace: Any, live_key: str) -> None:
    _block(workspace, reason=R.COMPLAINT)

    resp = _send(live_key, to=["sara@example.com", "ABEBE@example.com"])

    assert resp.status_code == 422
    body = resp.json()
    assert body["code"] == "RECIPIENT_SUPPRESSED"
    assert body["details"]["suppressed"] == [{"email": "abebe@example.com", "reason": "complaint"}]
    assert Message.objects.count() == 0


def test_refused_send_does_not_use_up_the_idempotency_key(workspace: Any, live_key: str) -> None:
    suppression = _block(workspace)
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {live_key}")

    first = client.post("/v1/emails", VALID_EMAIL, format="json", HTTP_IDEMPOTENCY_KEY="k1")
    suppression.delete()
    second = client.post("/v1/emails", VALID_EMAIL, format="json", HTTP_IDEMPOTENCY_KEY="k1")

    assert first.status_code == 422
    assert second.status_code == 202
    assert IdempotencyKey.objects.count() == 1


def test_another_workspaces_block_does_not_stop_a_send(
    live_key: str, make_workspace: Callable[..., Any]
) -> None:
    _block(make_workspace(sending_domain=None))

    assert _send(live_key).status_code == 202


def test_worker_fails_a_message_blocked_after_it_was_accepted(
    workspace: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    message = _message(workspace, status=Message.Status.QUEUED, ses_message_id="")
    _block(workspace)
    monkeypatch.setattr(tasks, "domain_may_send", lambda **_: True)
    deliver = mock.Mock()
    monkeypatch.setattr(tasks.delivery, "deliver", deliver)  # type: ignore[attr-defined]

    with mock.patch.object(tasks, "release_send_quota") as release:
        tasks.send_message(str(workspace.id), str(message.id))

    message.refresh_from_db()
    assert message.status == Message.Status.FAILED
    assert message.error_code == "RECIPIENT_SUPPRESSED"
    deliver.assert_not_called()
    release.assert_called_once()


def test_stand_in_demo_sample_bounce_blocks_the_next_send(
    workspace: Any,
    live_key: str,
    django_capture_on_commit_callbacks: Any,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """M2 exit demo, until AWS works: a signed sample bounce report blocks the address."""
    message = _message(workspace, to=["bounce@simulator.amazonses.com"])
    monkeypatch.setattr(feedback, "enqueue_report", feedback.apply_report)

    with django_capture_on_commit_callbacks(execute=True):
        assert (
            _post(_envelope(bounce_event(message, "bounce@simulator.amazonses.com"))).status_code
            == 200
        )

    resp = _send(live_key, to=["bounce@simulator.amazonses.com"])
    assert resp.status_code == 422
    assert resp.json()["code"] == "RECIPIENT_SUPPRESSED"


# --- Dashboard ---------------------------------------------------------------------


@pytest.mark.parametrize("role", ["OWNER", "ADMIN", "DEVELOPER"])
def test_allowed_roles_see_the_list_with_reasons(
    workspace: Any, make_member: Callable[..., Any], role: str
) -> None:
    _block(workspace, "a@example.com", R.BOUNCE)
    _block(workspace, "b@example.com", R.COMPLAINT)

    resp = _dashboard(make_member(workspace, role=role)).get(_url(workspace))

    assert resp.status_code == 200
    rows = {row["email"]: row for row in resp.json()["results"]}
    assert rows["a@example.com"]["reason"] == "bounce"
    assert rows["a@example.com"]["can_clear"] is True
    assert rows["b@example.com"]["can_clear"] is False


@pytest.mark.parametrize("role", ["VIEWER", "ACCOUNTANT"])
def test_other_roles_cannot_see_or_change_the_list(
    workspace: Any, make_member: Callable[..., Any], role: str
) -> None:
    suppression = _block(workspace)
    client = _dashboard(make_member(workspace, role=role))

    assert client.get(_url(workspace)).status_code == 403
    assert (
        client.post(_url(workspace), {"email": "x@example.com"}, format="json").status_code == 403
    )
    assert client.delete(_url(workspace, suppression.id)).status_code == 403
    assert Suppression.objects.count() == 1


def test_search_and_reason_filter(workspace: Any, make_member: Callable[..., Any]) -> None:
    _block(workspace, "abebe@example.com", R.BOUNCE)
    _block(workspace, "sara@example.com", R.COMPLAINT)
    client = _dashboard(make_member(workspace))

    by_search = client.get(_url(workspace), {"search": "ABEBE"}).json()["results"]
    by_reason = client.get(_url(workspace), {"reason": "complaint"}).json()["results"]

    assert [row["email"] for row in by_search] == ["abebe@example.com"]
    assert [row["email"] for row in by_reason] == ["sara@example.com"]
    assert client.get(_url(workspace), {"reason": "spam"}).status_code == 400


def test_member_adds_an_address_by_hand(
    workspace: Any, live_key: str, make_member: Callable[..., Any], audit_log: Any
) -> None:
    client = _dashboard(make_member(workspace, role="DEVELOPER"))

    resp = client.post(
        _url(workspace), {"email": " Abebe@Example.com ", "note": "Asked us to stop"}, format="json"
    )

    assert resp.status_code == 201
    assert resp.json()["reason"] == "manual"
    assert resp.json()["email"] == "abebe@example.com"
    assert ("suppression.added", {"email": "abebe@example.com", "reason": "manual"}) in audit_log(
        workspace
    )
    assert _send(live_key).status_code == 422


def test_adding_twice_or_an_invalid_address_is_refused(
    workspace: Any, make_member: Callable[..., Any]
) -> None:
    _block(workspace)
    client = _dashboard(make_member(workspace))

    twice = client.post(_url(workspace), {"email": "abebe@example.com"}, format="json")
    invalid = client.post(_url(workspace), {"email": "not an address"}, format="json")

    assert twice.status_code == 409
    assert twice.json()["code"] == "ALREADY_SUPPRESSED"
    assert invalid.status_code == 400


@pytest.mark.parametrize("reason", [R.BOUNCE, R.MANUAL])
def test_member_clears_a_bounce_or_manual_block(
    workspace: Any,
    live_key: str,
    make_member: Callable[..., Any],
    audit_log: Any,
    reason: str,
) -> None:
    suppression = _block(workspace, reason=reason)

    resp = _dashboard(make_member(workspace, role="DEVELOPER")).delete(
        _url(workspace, suppression.id)
    )

    assert resp.status_code == 204
    assert Suppression.objects.count() == 0
    assert ("suppression.cleared", {"email": "abebe@example.com", "reason": reason}) in audit_log(
        workspace
    )
    assert _send(live_key).status_code == 202


def test_a_complaint_can_never_be_cleared(workspace: Any, make_member: Callable[..., Any]) -> None:
    suppression = _block(workspace, reason=R.COMPLAINT)

    resp = _dashboard(make_member(workspace, role="OWNER")).delete(_url(workspace, suppression.id))

    assert resp.status_code == 409
    assert resp.json()["code"] == "COMPLAINT_CANNOT_BE_CLEARED"
    assert Suppression.objects.count() == 1


def test_another_workspaces_suppression_is_not_found(
    workspace: Any, make_workspace: Callable[..., Any], make_member: Callable[..., Any]
) -> None:
    other = make_workspace(sending_domain=None)
    theirs = _block(other)
    client = _dashboard(make_member(workspace))

    assert client.delete(_url(workspace, theirs.id)).status_code == 404
    assert client.get(_url(workspace)).json()["results"] == []
    assert client.get(_url(other)).status_code == 404
    assert Suppression.objects.count() == 1


@pytest.mark.parametrize("status", ["SUSPENDED", "ARCHIVED"])
def test_disabled_workspace_can_read_but_not_change(
    make_workspace: Callable[..., Any], make_member: Callable[..., Any], status: str
) -> None:
    workspace = make_workspace(status=status, sending_domain=None)
    suppression = _block(workspace)
    client = _dashboard(make_member(workspace))

    assert client.get(_url(workspace)).status_code == 200
    for resp in (
        client.post(_url(workspace), {"email": "x@example.com"}, format="json"),
        client.delete(_url(workspace, suppression.id)),
    ):
        assert resp.status_code == 403
        assert resp.json()["code"] == "WORKSPACE_DISABLED"
