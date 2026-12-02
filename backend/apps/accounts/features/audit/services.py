from __future__ import annotations

import uuid
from typing import Any

from apps.accounts.models import AuditEvent, User

_FORBIDDEN_METADATA_KEYS = frozenset(
    {
        "password",
        "current_password",
        "new_password",
        "secret",
        "token",
        "raw_token",
        "raw_key",
        "token_hash",
        "key_hash",
    }
)


def _sanitize_metadata(metadata: dict[str, Any] | None) -> dict[str, Any]:
    if not metadata:
        return {}
    return {k: v for k, v in metadata.items() if k.lower() not in _FORBIDDEN_METADATA_KEYS}


def record_audit_event(
    *,
    workspace_id: uuid.UUID,
    actor: User | None,
    action: str,
    target_type: str,
    target_id: uuid.UUID | None = None,
    metadata: dict[str, Any] | None = None,
) -> AuditEvent:
    """Persist an immutable workspace audit log row (call inside `transaction.atomic()`)."""
    event = AuditEvent.objects.create(
        workspace_id=workspace_id,
        actor=actor,
        action=action,
        target_type=target_type,
        target_id=target_id,
        metadata=_sanitize_metadata(metadata),
    )
    assert isinstance(event, AuditEvent)
    return event
