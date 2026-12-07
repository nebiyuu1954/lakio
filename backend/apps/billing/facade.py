"""Public Python facade exposed by billing to sibling apps (ADR-0001).

M1 ships an "allow all" stub so sending works before real billing (M4). The three
calls already follow the quota rule (CLAUDE.md, architecture rule 6): reserve when a
message is queued, commit when SES accepts it, release when it fails or is cancelled.
M4 replaces the bodies, and decides how a refused reservation is reported.
"""

from __future__ import annotations

import uuid


def reserve_send_quota(*, workspace_id: uuid.UUID, message_id: uuid.UUID, units: int) -> None:
    """Hold quota for a queued message. M1: always allowed, nothing recorded."""
    del workspace_id, message_id, units


def commit_send_quota(*, workspace_id: uuid.UUID, message_id: uuid.UUID) -> None:
    """Turn a reservation into a charge once SES accepted the message. M1: no-op."""
    del workspace_id, message_id


def release_send_quota(*, workspace_id: uuid.UUID, message_id: uuid.UUID) -> None:
    """Give a reservation back when the message failed or was cancelled. M1: no-op."""
    del workspace_id, message_id
