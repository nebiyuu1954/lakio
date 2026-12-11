"""`Idempotency-Key` handling for `/v1` sends (ADR-0020, docs/features/mail/idempotency.md).

A keyed request runs inside one transaction that first inserts the key's row. The
unique rule on (workspace, key) decides a race: a second identical request waits on
that insert until the first commits, then finds the row and replays its answer. The
message and the remembered answer commit together, so a failed or refused request
remembers nothing and the key stays free.
"""

from __future__ import annotations

import hashlib
import json
import re
import uuid
from collections.abc import Callable
from dataclasses import dataclass
from datetime import timedelta
from typing import Any

from django.db import IntegrityError, OperationalError, connection, transaction
from django.utils import timezone
from rest_framework import serializers
from rest_framework import status as http_status

from apps.mail.models import IdempotencyKey
from apps.mail.models.idempotency_key import MAX_KEY_LENGTH
from core.exceptions import DomainError

HEADER = "Idempotency-Key"
REPLAYED_HEADER = "Idempotent-Replayed"
KEY_TTL = timedelta(hours=24)
# How long a retry waits for an identical request that is still saving.
LOCK_WAIT = "5s"
_PRINTABLE_ASCII = re.compile(r"^[\x20-\x7e]+$")
_LOCK_NOT_AVAILABLE = "55P03"


class IdempotencyKeyMismatchError(DomainError):
    default_code = "IDEMPOTENCY_KEY_MISMATCH"
    default_message = (
        "This Idempotency-Key was already used for a different request. "
        "Use a new key for a new email."
    )
    status_code = http_status.HTTP_422_UNPROCESSABLE_ENTITY


class IdempotencyRequestInProgressError(DomainError):
    default_code = "IDEMPOTENCY_REQUEST_IN_PROGRESS"
    default_message = "A request with this Idempotency-Key is still being processed. Retry shortly."
    status_code = http_status.HTTP_409_CONFLICT


@dataclass(frozen=True)
class Outcome:
    """The answer to send back, and whether it is a replay of an earlier one."""

    status_code: int
    body: dict[str, Any]
    replayed: bool


def read_key(headers: Any) -> str | None:
    """Return the request's `Idempotency-Key`, or None; refuse a malformed one with `400`."""
    key = headers.get(HEADER)
    if key is None:
        return None
    if not key or len(key) > MAX_KEY_LENGTH or not _PRINTABLE_ASCII.match(key):
        raise serializers.ValidationError(
            {HEADER: [f"Must be 1-{MAX_KEY_LENGTH} printable ASCII characters."]}
        )
    return str(key)


def fingerprint(*, method: str, path: str, data: Any) -> str:
    """One-way hash of the request; field order and whitespace do not change it."""
    canonical = json.dumps(
        {"method": method.upper(), "path": path, "body": data},
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        default=str,
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def run_once(
    *,
    workspace_id: uuid.UUID,
    key: str,
    request_fingerprint: str,
    perform: Callable[[], tuple[int, dict[str, Any], uuid.UUID | None]],
) -> Outcome:
    """Run `perform` once per workspace and key; replay its answer on a matching retry.

    `perform` returns (status code, response body, message id). If it raises, the
    transaction rolls back and the key is not remembered.
    """
    try:
        with transaction.atomic():
            _limit_lock_wait()
            now = timezone.now()
            # An expired key counts as new: drop its old row before claiming.
            IdempotencyKey.objects.for_workspace(workspace_id).filter(
                key=key, expires_at__lte=now
            ).delete()
            try:
                with transaction.atomic():
                    record = IdempotencyKey.objects.create(
                        workspace_id=workspace_id,
                        key=key,
                        request_fingerprint=request_fingerprint,
                        expires_at=now + KEY_TTL,
                    )
            except IntegrityError:
                return _replay(workspace_id, key, request_fingerprint)

            status_code, body, message_id = perform()
            record.response_status_code = status_code
            record.response_body = body
            record.message_id = message_id
            record.save(update_fields=["response_status_code", "response_body", "message"])
            return Outcome(status_code=status_code, body=body, replayed=False)
    except OperationalError as exc:
        if _is_lock_timeout(exc):
            raise IdempotencyRequestInProgressError() from exc
        raise


def _replay(workspace_id: uuid.UUID, key: str, request_fingerprint: str) -> Outcome:
    existing = (
        IdempotencyKey.objects.for_workspace(workspace_id)
        .filter(key=key, response_status_code__isnull=False)
        .first()
    )
    if existing is None:
        # Deleted between the insert and this read (a sweep); the caller may retry.
        raise IdempotencyRequestInProgressError()
    if existing.request_fingerprint != request_fingerprint:
        raise IdempotencyKeyMismatchError()
    assert existing.response_status_code is not None
    return Outcome(
        status_code=existing.response_status_code,
        body=dict(existing.response_body or {}),
        replayed=True,
    )


def _limit_lock_wait() -> None:
    """Make a retry give up after `LOCK_WAIT` instead of waiting forever on a stuck insert."""
    with connection.cursor() as cursor:
        cursor.execute(f"SET LOCAL lock_timeout = '{LOCK_WAIT}'")


def _is_lock_timeout(exc: OperationalError) -> bool:
    cause = exc.__cause__
    return getattr(cause, "sqlstate", None) == _LOCK_NOT_AVAILABLE
