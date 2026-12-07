from __future__ import annotations

import uuid
from typing import Any

from rest_framework.exceptions import NotFound

from apps.mail.models import Message


def get_message(*, workspace_id: Any, message_id: str) -> Message:
    """Return the workspace's message, or `404` for an unknown or foreign id."""
    try:
        parsed = uuid.UUID(message_id)
    except ValueError as exc:
        raise NotFound("Email not found.") from exc
    message: Message | None = Message.objects.for_workspace(workspace_id).filter(pk=parsed).first()
    if message is None:
        raise NotFound("Email not found.")
    return message
