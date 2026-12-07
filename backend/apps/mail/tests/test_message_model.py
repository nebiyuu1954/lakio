from __future__ import annotations

from collections.abc import Callable
from typing import Any

import pytest
from django.db import IntegrityError, transaction

from apps.mail.models import Message


def _message(workspace: Any, **overrides: Any) -> Message:
    fields: dict[str, Any] = {
        "workspace": workspace,
        "from_email": "otp@addispay.et",
        "to": ["abebe@example.com"],
        "subject": "Your login code",
        "text": "Your code is 482913",
    }
    fields.update(overrides)
    message: Message = Message.objects.create(**fields)
    return message


@pytest.mark.django_db
def test_new_message_is_queued_transactional(make_workspace: Callable[..., Any]) -> None:
    message = _message(make_workspace())
    message.refresh_from_db()
    assert message.status == Message.Status.QUEUED
    assert message.stream == Message.Stream.TRANSACTIONAL
    assert message.sent_at is None
    assert message.ses_message_id == ""


@pytest.mark.django_db
def test_messages_are_isolated_per_workspace(make_workspace: Callable[..., Any]) -> None:
    ws_a = make_workspace(name="A")
    ws_b = make_workspace(name="B")
    mine = _message(ws_a)
    _message(ws_b)

    assert list(Message.objects.for_workspace(ws_a)) == [mine]
    assert not Message.objects.for_workspace(ws_b).filter(pk=mine.pk).exists()
    assert not Message.objects.for_workspace(None).exists()


@pytest.mark.django_db
@pytest.mark.parametrize(
    "overrides",
    [
        {"html": "", "text": ""},
        {"to": []},
        {"status": "delivered"},
    ],
    ids=["no-body", "no-recipient", "unknown-status"],
)
def test_database_refuses_invalid_messages(
    make_workspace: Callable[..., Any], overrides: dict[str, Any]
) -> None:
    workspace = make_workspace()
    with pytest.raises(IntegrityError), transaction.atomic():
        _message(workspace, **overrides)


@pytest.mark.django_db
def test_html_only_message_is_allowed(make_workspace: Callable[..., Any]) -> None:
    message = _message(make_workspace(), text="", html="<p>Hi</p>")
    assert message.pk is not None


@pytest.mark.django_db
def test_deleting_the_api_key_keeps_the_message(
    make_workspace: Callable[..., Any], make_api_key: Callable[..., Any]
) -> None:
    workspace = make_workspace()
    _, key = make_api_key(workspace)
    message = _message(workspace, api_key=key)

    key.delete()
    message.refresh_from_db()
    assert message.api_key_id is None
