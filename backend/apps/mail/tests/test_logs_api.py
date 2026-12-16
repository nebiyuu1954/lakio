"""The dashboard Logs endpoints (docs/features/mail/logs.md)."""

from __future__ import annotations

from collections.abc import Callable
from datetime import timedelta
from typing import Any

import pytest
from django.utils import timezone
from rest_framework.test import APIClient

from apps.mail.models import Message, MessageEvent

pytestmark = pytest.mark.django_db

Status = Message.Status


@pytest.fixture
def workspace(make_workspace: Callable[..., Any]) -> Any:
    return make_workspace()


def _dashboard(user: Any) -> APIClient:
    client = APIClient(enforce_csrf_checks=True)
    client.force_login(user)
    return client


def _url(workspace: Any, message_id: Any = None) -> str:
    base = f"/api/workspaces/{workspace.id}/messages"
    return f"{base}/{message_id}" if message_id else base


def _message(workspace: Any, **fields: Any) -> Message:
    message: Message = Message.objects.create(
        workspace=workspace,
        from_email=fields.pop("from_email", "otp@addispay.et"),
        to=fields.pop("to", ["abebe@example.com"]),
        subject=fields.pop("subject", "Your code"),
        html=fields.pop("html", "<p>Your code is 482913</p>"),
        text=fields.pop("text", "Your code is 482913"),
        status=fields.pop("status", Status.SENT),
        **fields,
    )
    return message


def _ids(resp: Any) -> list[str]:
    return [row["id"] for row in resp.json()["results"]]


@pytest.mark.parametrize("role", ["OWNER", "ADMIN", "DEVELOPER", "VIEWER"])
def test_members_who_see_logs_get_the_list_newest_first(
    workspace: Any, make_member: Callable[..., Any], role: str
) -> None:
    older = _message(workspace, subject="First")
    newer = _message(workspace, subject="Second")
    Message.objects.filter(pk=older.pk).update(created_at=timezone.now() - timedelta(hours=1))

    resp = _dashboard(make_member(workspace, role=role)).get(_url(workspace))

    assert resp.status_code == 200
    assert _ids(resp) == [str(newer.id), str(older.id)]
    row = resp.json()["results"][0]
    assert row["to"] == ["abebe@example.com"]
    assert row["status"] == "sent"
    assert "html" not in row and "text" not in row


def test_accountant_never_sees_logs(workspace: Any, make_member: Callable[..., Any]) -> None:
    message = _message(workspace)
    client = _dashboard(make_member(workspace, role="ACCOUNTANT"))

    assert client.get(_url(workspace)).status_code == 403
    assert client.get(_url(workspace, message.id)).status_code == 403


def test_signed_out_visitors_are_refused(workspace: Any) -> None:
    resp = APIClient().get(_url(workspace))

    assert resp.status_code in (401, 403)


def test_another_workspaces_emails_are_invisible(
    workspace: Any, make_workspace: Callable[..., Any], make_member: Callable[..., Any]
) -> None:
    other = make_workspace(sending_domain=None)
    theirs = _message(other, subject="Theirs")
    mine = _message(workspace, subject="Mine")
    client = _dashboard(make_member(workspace))

    assert _ids(client.get(_url(workspace))) == [str(mine.id)]
    # Their email through my workspace's address: 404, never 403.
    assert client.get(_url(workspace, theirs.id)).status_code == 404
    # My login cannot open the other workspace at all.
    assert client.get(_url(other)).status_code == 404


def test_status_filter_and_search(workspace: Any, make_member: Callable[..., Any]) -> None:
    bounced = _message(workspace, to=["Hana@Example.com"], status=Status.BOUNCED)
    receipt = _message(workspace, to=["sara@example.com"], subject="Your receipt")
    _message(workspace, to=["kebede@example.com"], subject="Welcome")
    client = _dashboard(make_member(workspace))

    assert _ids(client.get(_url(workspace), {"status": "bounced"})) == [str(bounced.id)]
    # Part of an address, any case.
    assert _ids(client.get(_url(workspace), {"search": "hana@exa"})) == [str(bounced.id)]
    # Part of the subject.
    assert _ids(client.get(_url(workspace), {"search": "RECEIPT"})) == [str(receipt.id)]
    both = client.get(_url(workspace), {"search": "receipt", "status": "bounced"})
    assert _ids(both) == []


def test_an_unknown_status_filter_is_refused(
    workspace: Any, make_member: Callable[..., Any]
) -> None:
    resp = _dashboard(make_member(workspace)).get(_url(workspace), {"status": "opened"})

    assert resp.status_code == 400


def test_the_list_is_paged(workspace: Any, make_member: Callable[..., Any]) -> None:
    for i in range(27):
        _message(workspace, subject=f"Email {i}")

    resp = _dashboard(make_member(workspace)).get(_url(workspace))

    assert resp.json()["count"] == 27
    assert len(resp.json()["results"]) == 25
    assert resp.json()["next"] is not None


@pytest.mark.parametrize("role", ["OWNER", "ADMIN", "DEVELOPER"])
def test_builders_see_the_email_body_and_timeline(
    workspace: Any, make_member: Callable[..., Any], role: str
) -> None:
    message = _message(workspace, to=["abebe@example.com", "sara@example.com"])
    now = timezone.now()
    MessageEvent.objects.create(
        workspace=workspace,
        message=message,
        kind=MessageEvent.Kind.DELIVERED,
        recipient="abebe@example.com",
        occurred_at=now,
    )
    MessageEvent.objects.create(
        workspace=workspace,
        message=message,
        kind=MessageEvent.Kind.BOUNCED,
        recipient="sara@example.com",
        detail={"bounce_type": "Permanent"},
        occurred_at=now - timedelta(seconds=5),
    )

    resp = _dashboard(make_member(workspace, role=role)).get(_url(workspace, message.id))

    assert resp.status_code == 200
    body = resp.json()
    assert body["content_visible"] is True
    assert body["html"] == "<p>Your code is 482913</p>"
    assert body["text"] == "Your code is 482913"
    # Oldest first.
    assert [(e["kind"], e["recipient"]) for e in body["events"]] == [
        ("bounced", "sara@example.com"),
        ("delivered", "abebe@example.com"),
    ]


def test_viewer_sees_the_timeline_but_never_the_body(
    workspace: Any, make_member: Callable[..., Any]
) -> None:
    message = _message(workspace)

    resp = _dashboard(make_member(workspace, role="VIEWER")).get(_url(workspace, message.id))

    assert resp.status_code == 200
    body = resp.json()
    assert body["content_visible"] is False
    assert body["html"] is None
    assert body["text"] is None
    assert "482913" not in resp.content.decode()


def test_the_timeline_never_shows_another_workspaces_events(
    workspace: Any, make_workspace: Callable[..., Any], make_member: Callable[..., Any]
) -> None:
    other = make_workspace(sending_domain=None)
    message = _message(workspace)
    # A row that wrongly points at my email but belongs to another workspace.
    MessageEvent.objects.create(
        workspace=other,
        message=message,
        kind=MessageEvent.Kind.COMPLAINED,
        recipient="abebe@example.com",
        occurred_at=timezone.now(),
    )

    resp = _dashboard(make_member(workspace)).get(_url(workspace, message.id))

    assert resp.json()["events"] == []


def test_suspended_workspace_can_still_read_its_logs(
    make_workspace: Callable[..., Any], make_member: Callable[..., Any]
) -> None:
    workspace = make_workspace(status="SUSPENDED")
    message = _message(workspace)
    client = _dashboard(make_member(workspace))

    assert client.get(_url(workspace)).status_code == 200
    assert client.get(_url(workspace, message.id)).status_code == 200
