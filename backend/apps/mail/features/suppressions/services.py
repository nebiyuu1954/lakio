"""The per-workspace "do not send" list (ADR-0023, docs/features/mail/suppressions.md)."""

from __future__ import annotations

import uuid
from collections.abc import Iterable
from typing import Any

from django.db import IntegrityError, transaction
from django.db.models import QuerySet
from django.http import Http404
from rest_framework import status as http_status

from apps.accounts.facade import record_workspace_audit_event
from apps.mail.models import Suppression
from core.exceptions import DomainError

Reason = Suppression.Reason
TARGET_TYPE = "suppression"
# A stronger reason replaces a weaker one; a complaint is never cleared.
REASON_RANK: dict[str, int] = {Reason.MANUAL: 1, Reason.BOUNCE: 2, Reason.COMPLAINT: 3}
CLEARABLE = frozenset({Reason.MANUAL, Reason.BOUNCE})


class RecipientSuppressedError(DomainError):
    default_code = "RECIPIENT_SUPPRESSED"
    default_message = (
        "One or more recipients are on this workspace's suppression list. "
        "Remove them and send again."
    )
    status_code = http_status.HTTP_422_UNPROCESSABLE_ENTITY


class AlreadySuppressedError(DomainError):
    default_code = "ALREADY_SUPPRESSED"
    default_message = "This address is already on the suppression list."
    status_code = http_status.HTTP_409_CONFLICT


class ComplaintCannotBeClearedError(DomainError):
    default_code = "COMPLAINT_CANNOT_BE_CLEARED"
    default_message = (
        "This person marked your email as spam. Their address can never be removed "
        "from the suppression list."
    )
    status_code = http_status.HTTP_409_CONFLICT


def _normalise(addresses: Iterable[str]) -> list[str]:
    return sorted({address.strip().lower() for address in addresses})


def suppressed_among(*, workspace_id: uuid.UUID, addresses: Iterable[str]) -> list[Suppression]:
    """The workspace's suppressions for any of `addresses` (case ignored)."""
    return list(
        Suppression.objects.for_workspace(workspace_id)
        .filter(email__in=_normalise(addresses))
        .order_by("email")
    )


def ensure_not_suppressed(*, workspace_id: uuid.UUID, addresses: Iterable[str]) -> None:
    """Refuse a send to any suppressed address, naming each one and why."""
    found = suppressed_among(workspace_id=workspace_id, addresses=addresses)
    if found:
        raise RecipientSuppressedError(
            details={"suppressed": [{"email": s.email, "reason": s.reason} for s in found]}
        )


def record_from_feedback(
    *,
    workspace_id: uuid.UUID,
    email: str,
    reason: str,
    message_id: uuid.UUID,
    detail: dict[str, Any],
) -> None:
    """Add (or strengthen) a suppression from Amazon's bounce or complaint report."""
    email = email.strip().lower()
    with transaction.atomic():
        suppression, created = Suppression.objects.get_or_create(
            workspace_id=workspace_id,
            email=email,
            defaults={"reason": reason, "message_id": message_id, "detail": detail},
        )
        if created:
            return
        weaker = [r for r, rank in REASON_RANK.items() if rank < REASON_RANK[reason]]
        Suppression.objects.for_workspace(workspace_id).filter(
            pk=suppression.pk, reason__in=weaker
        ).update(reason=reason, message_id=message_id, detail=detail)


def list_suppressions(
    *, workspace_id: uuid.UUID, search: str | None = None, reason: str | None = None
) -> QuerySet[Suppression]:
    """The workspace's suppressions, newest first, optionally searched and filtered."""
    queryset = Suppression.objects.for_workspace(workspace_id).order_by("-created_at", "email")
    if search:
        queryset = queryset.filter(email__icontains=search.strip().lower())
    if reason:
        queryset = queryset.filter(reason=reason)
    return queryset


def add_manual(*, workspace_id: uuid.UUID, actor: Any, email: str, note: str) -> Suppression:
    """A member blocks an address by hand."""
    email = email.strip().lower()
    try:
        with transaction.atomic():
            suppression: Suppression = Suppression.objects.create(
                workspace_id=workspace_id,
                email=email,
                reason=Reason.MANUAL,
                note=note,
                created_by=actor,
            )
            _audit(suppression, actor=actor, action="suppression.added")
    except IntegrityError as exc:
        raise AlreadySuppressedError() from exc
    return suppression


def clear(*, workspace_id: uuid.UUID, actor: Any, suppression_id: uuid.UUID) -> None:
    """A member removes an accidental bounce or manual block; never a complaint."""
    with transaction.atomic():
        suppression = (
            Suppression.objects.for_workspace(workspace_id)
            .select_for_update()
            .filter(pk=suppression_id)
            .first()
        )
        if suppression is None:
            raise Http404
        if suppression.reason not in CLEARABLE:
            raise ComplaintCannotBeClearedError()
        _audit(suppression, actor=actor, action="suppression.cleared")
        suppression.delete()


def _audit(suppression: Suppression, *, actor: Any, action: str) -> None:
    record_workspace_audit_event(
        workspace_id=suppression.workspace_id,
        actor=actor,
        action=action,
        target_type=TARGET_TYPE,
        target_id=suppression.id,
        metadata={"email": suppression.email, "reason": suppression.reason},
    )
