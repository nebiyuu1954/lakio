"""Read-only queries behind the dashboard Logs page (docs/features/mail/logs.md)."""

from __future__ import annotations

import uuid

from django.db.models import F, Func, Prefetch, Q, QuerySet, TextField, Value
from django.http import Http404

from apps.mail.models import Attachment, Message, MessageEvent


class _JoinedRecipients(Func):
    """Recipients as one string, so a search can match part of an address."""

    function = "array_to_string"
    output_field = TextField()

    def __init__(self) -> None:
        super().__init__(F("to"), Value(","), output_field=TextField())


def list_messages(
    *, workspace_id: uuid.UUID, search: str | None = None, status: str | None = None
) -> QuerySet[Message]:
    """The workspace's emails, newest first, optionally searched and filtered by status."""
    queryset = Message.objects.for_workspace(workspace_id).order_by("-created_at", "-id")
    if status:
        queryset = queryset.filter(status=status)
    search = (search or "").strip()
    if search:
        queryset = queryset.annotate(recipients_text=_JoinedRecipients()).filter(
            Q(recipients_text__icontains=search) | Q(subject__icontains=search)
        )
    return queryset


def get_message(*, workspace_id: uuid.UUID, message_id: uuid.UUID) -> Message:
    """One email with its timeline; another workspace's email is a 404."""
    events = MessageEvent.objects.for_workspace(workspace_id).order_by("occurred_at", "created_at")
    message: Message | None = (
        Message.objects.for_workspace(workspace_id)
        .prefetch_related(
            Prefetch("events", queryset=events),
            Prefetch(
                "attachments",
                queryset=Attachment.objects.for_workspace(workspace_id).order_by("position"),
            ),
        )
        .filter(pk=message_id)
        .first()
    )
    if message is None:
        raise Http404
    return message
