"""The message status machine (ADR-0021, docs/features/mail/send-email.md#state-changes).

Every status change goes through `move()`. It updates the row only if its current
status is one the target may follow, in one conditional database update, so two
changes arriving at once cannot both win and a late or repeated change is ignored.

Amazon's outcomes are ranked delivered < bounced < complained: a stronger outcome
replaces a weaker one, never the reverse. For an email to several addresses, applying
each address's outcome in turn leaves the most serious one on the message.
"""

from __future__ import annotations

import logging
import uuid
from typing import Any

from django.utils import timezone

from apps.mail.models import Message

logger = logging.getLogger(__name__)

Status = Message.Status

# Amazon's outcomes, weakest first.
OUTCOME_RANK: dict[str, int] = {
    Status.DELIVERED: 1,
    Status.BOUNCED: 2,
    Status.COMPLAINED: 3,
}

# Statuses meaning "handed to Amazon, or may have been": an outcome may follow any of
# them. `failed` is included because Amazon is the truth after a timeout (ADR-0021).
_HANDED_OVER: frozenset[str] = frozenset({Status.SENDING, Status.SENT, Status.FAILED})


def _outcome_may_follow(outcome: str) -> frozenset[str]:
    weaker = {s for s, rank in OUTCOME_RANK.items() if rank < OUTCOME_RANK[outcome]}
    return _HANDED_OVER | weaker


# Target status -> the statuses it may follow. Anything not listed is refused.
ALLOWED_FROM: dict[str, frozenset[str]] = {
    Status.SENDING: frozenset({Status.QUEUED}),
    Status.SENT: frozenset({Status.SENDING}),
    Status.FAILED: frozenset({Status.QUEUED, Status.SENDING}),
    Status.DELIVERED: _outcome_may_follow(Status.DELIVERED),
    Status.BOUNCED: _outcome_may_follow(Status.BOUNCED),
    Status.COMPLAINED: _outcome_may_follow(Status.COMPLAINED),
}


def may_move(current: str, target: str) -> bool:
    """Whether a message in `current` may move to `target`."""
    return current in ALLOWED_FROM.get(target, frozenset())


def move(
    *,
    workspace_id: uuid.UUID,
    message_id: uuid.UUID,
    to: str,
    **fields: Any,
) -> bool:
    """Move one message to `to` (with extra `fields`) if allowed; return whether it moved.

    A refused move changes nothing, including `fields`, and is logged, not raised:
    late, repeated, and out-of-order updates are normal (ADR-0021).
    """
    if to not in ALLOWED_FROM:
        raise ValueError(f"Unknown target status: {to!r}")
    moved = (
        Message.objects.for_workspace(workspace_id)
        .filter(pk=message_id, status__in=ALLOWED_FROM[to])
        .update(status=to, updated_at=timezone.now(), **fields)
    )
    if not moved:
        logger.info(
            "Status move ignored [workspace=%s message=%s to=%s]",
            workspace_id,
            message_id,
            to,
        )
    return bool(moved)
