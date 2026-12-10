"""Sending domain rules (docs/features/mail/domains.md, ADR-0016, ADR-0018)."""

from __future__ import annotations

import logging
import uuid
from datetime import timedelta
from typing import Any

from django.db import IntegrityError, connection, transaction
from django.db.models import Q
from django.utils import timezone
from rest_framework import status as http_status
from rest_framework.exceptions import NotFound

from apps.accounts.facade import WorkspaceRole, record_workspace_audit_event
from apps.mail.features.domains import ses
from apps.mail.models import Domain
from core.exceptions import DomainError

logger = logging.getLogger(__name__)

DELETE_ROLES = (WorkspaceRole.OWNER, WorkspaceRole.ADMIN)
VERIFY_COOLDOWN = timedelta(seconds=10)
# Each domain is an identity in Lakio's one shared SES account (about 10,000 per region),
# and the pending check asks SES about every PENDING one, so both are capped.
MAX_DOMAINS_PER_WORKSPACE = 10
MAX_PENDING_PER_USER = 10
TARGET_TYPE = "domain"

_S = Domain.Status
# Every allowed state change; anything else is refused (domains.md, "State changes").
ALLOWED_TRANSITIONS = frozenset(
    {
        (_S.PENDING, _S.VERIFIED),
        (_S.PENDING, _S.FAILED),
        (_S.VERIFIED, _S.DEGRADED),
        (_S.DEGRADED, _S.VERIFIED),
        (_S.VERIFIED, _S.FAILED),
        (_S.DEGRADED, _S.FAILED),
        (_S.FAILED, _S.PENDING),
    }
)


class DomainAlreadyAddedError(DomainError):
    default_code = "DOMAIN_ALREADY_ADDED"
    default_message = "This domain is already in this workspace."
    status_code = http_status.HTTP_409_CONFLICT


class DomainUnavailableError(DomainError):
    default_code = "DOMAIN_UNAVAILABLE"
    default_message = (
        "This domain is already used by another Lakio workspace. Contact support if you own it."
    )
    status_code = http_status.HTTP_409_CONFLICT


class DomainLimitReachedError(DomainError):
    default_code = "DOMAIN_LIMIT_REACHED"
    default_message = "This workspace already has the most domains allowed."
    status_code = http_status.HTTP_409_CONFLICT


class InsufficientRoleError(DomainError):
    default_code = "INSUFFICIENT_ROLE"
    default_message = "Only workspace OWNERs and ADMINs may delete a domain."
    status_code = http_status.HTTP_403_FORBIDDEN


class VerifyTooSoonError(DomainError):
    default_code = "RATE_LIMITED"
    default_message = "This domain was checked a moment ago. Try again in a few seconds."
    status_code = http_status.HTTP_429_TOO_MANY_REQUESTS


class SesUnavailableError(DomainError):
    default_code = "SES_UNAVAILABLE"
    default_message = "Amazon SES could not be reached. Try again in a moment."
    status_code = http_status.HTTP_503_SERVICE_UNAVAILABLE


def lock_name(name: str) -> None:
    """Serialize every SES change for one name across workspaces (inside a transaction)."""
    with connection.cursor() as cursor:
        cursor.execute("SELECT pg_advisory_xact_lock(hashtext(%s))", [f"mail.domain:{name}"])


def _audit(
    domain: Domain, *, actor: Any, action: str, metadata: dict[str, Any], **extra: Any
) -> None:
    record_workspace_audit_event(
        workspace_id=domain.workspace_id,
        actor=actor,
        action=action,
        target_type=TARGET_TYPE,
        target_id=domain.id,
        metadata={"name": domain.name, **metadata},
        **extra,
    )


def _held_elsewhere(name: str, workspace_id: uuid.UUID) -> bool:
    # Deliberately across workspaces: a name is held once in all of Lakio (ADR-0018).
    # Only a yes/no leaves this function, never the other workspace.
    return (
        Domain.objects.filter(name=name, status__in=Domain.HOLDING_STATUSES)
        .exclude(workspace_id=workspace_id)
        .exists()
    )


def _release_failed_elsewhere(name: str, workspace_id: uuid.UUID) -> None:
    """Remove `FAILED` rows of `name` in other workspaces; they no longer hold it."""
    for stale in Domain.objects.filter(name=name, status=_S.FAILED).exclude(
        workspace_id=workspace_id
    ):
        _audit(stale, actor=None, action="domain.released", metadata={"reason": "claimed"})
        stale.delete()


def get_workspace_domain(*, workspace_id: uuid.UUID, domain_id: uuid.UUID) -> Domain:
    """Return the workspace's domain, or `404` for an unknown or foreign id."""
    domain: Domain | None = Domain.objects.for_workspace(workspace_id).filter(pk=domain_id).first()
    if domain is None:
        raise NotFound("Domain not found.")
    return domain


def _ensure_pending_room(actor: Any) -> None:
    """Refuse when `actor` already has `MAX_PENDING_PER_USER` domains waiting, anywhere."""
    if actor is None:
        return
    # Deliberately across workspaces, so opening more workspaces does not lift the cap.
    pending = Domain.objects.filter(created_by=actor, status=_S.PENDING).count()
    if pending >= MAX_PENDING_PER_USER:
        raise DomainLimitReachedError(
            message=(
                f"You already have {MAX_PENDING_PER_USER} domains waiting to verify. "
                "Finish or delete one first."
            ),
            details={"limit": MAX_PENDING_PER_USER, "kind": "pending_per_user"},
        )


def add_domain(*, workspace_id: uuid.UUID, actor: Any, name: str) -> Domain:
    """Add an already-normalized `name` to the workspace and start SES verification."""
    if Domain.objects.for_workspace(workspace_id).filter(name=name).exists():
        raise DomainAlreadyAddedError()
    if Domain.objects.for_workspace(workspace_id).count() >= MAX_DOMAINS_PER_WORKSPACE:
        raise DomainLimitReachedError(
            message=(
                f"A workspace can have at most {MAX_DOMAINS_PER_WORKSPACE} domains. "
                "Delete one you no longer use first."
            ),
            details={"limit": MAX_DOMAINS_PER_WORKSPACE, "kind": "per_workspace"},
        )
    _ensure_pending_room(actor)
    try:
        with transaction.atomic():
            lock_name(name)
            if _held_elsewhere(name, workspace_id):
                raise DomainUnavailableError()
            _release_failed_elsewhere(name, workspace_id)
            try:
                tokens = ses.create_identity(name)
            except ses.SesUnavailableError as exc:
                raise SesUnavailableError() from exc
            now = timezone.now()
            domain: Domain = Domain.objects.create(
                workspace_id=workspace_id,
                name=name,
                status=_S.PENDING,
                dkim_tokens=list(tokens),
                created_by=actor,
                last_checked_at=now,
            )
            _audit(domain, actor=actor, action="domain.added", metadata={})
    except IntegrityError as exc:
        # Lost a race with another request for the same name.
        raise DomainUnavailableError() from exc
    return domain


def next_status(current: str, ses_status: str) -> str:
    """Map SES's DKIM status onto a Lakio state, given the state we are in now."""
    if ses_status == "SUCCESS":
        return _S.VERIFIED
    if ses_status == "FAILED":
        return _S.FAILED
    if ses_status == "TEMPORARY_FAILURE" and current in Domain.SENDING_STATUSES:
        return _S.DEGRADED
    # NOT_STARTED, PENDING, or a temporary failure before the first success: no news.
    return current


def apply_dkim_state(domain: Domain, state: ses.DkimState, *, actor: Any) -> Domain:
    """Record SES's verdict on `domain`, changing state only along an allowed path.

    The update is conditional on the state we read, so a slower, older answer from a
    parallel check can never overwrite a newer one.
    """
    now = timezone.now()
    target = next_status(domain.status, state.status)
    changes: dict[str, Any] = {"last_checked_at": now, "updated_at": now}
    if state.tokens and list(state.tokens) != domain.dkim_tokens:
        changes["dkim_tokens"] = list(state.tokens)
    moved = target != domain.status and (domain.status, target) in ALLOWED_TRANSITIONS
    if moved:
        changes["status"] = target
        if target == _S.VERIFIED and domain.verified_at is None:
            changes["verified_at"] = now
    with transaction.atomic():
        updated = (
            Domain.objects.for_workspace(domain.workspace_id)
            .filter(pk=domain.pk, status=domain.status)
            .update(**changes)
        )
        if updated and moved:
            _audit(
                domain,
                actor=actor,
                action="domain.status_changed",
                metadata={"from_status": domain.status, "to_status": target},
            )
    domain.refresh_from_db()
    return domain


def _claim_check(domain: Domain) -> None:
    """Allow one check per domain every `VERIFY_COOLDOWN`, safely under parallel presses."""
    now = timezone.now()
    claimed = (
        Domain.objects.for_workspace(domain.workspace_id)
        .filter(pk=domain.pk)
        .filter(Q(last_checked_at__isnull=True) | Q(last_checked_at__lte=now - VERIFY_COOLDOWN))
        .update(last_checked_at=now)
    )
    if not claimed:
        retry_after = VERIFY_COOLDOWN.total_seconds()
        if domain.last_checked_at is not None:
            remaining = domain.last_checked_at + VERIFY_COOLDOWN - now
            retry_after = max(1.0, remaining.total_seconds())
        raise VerifyTooSoonError(details={"retry_after": int(retry_after + 0.999)})


def _restart_failed(domain: Domain, *, actor: Any) -> Domain:
    """Start SES verification again for a `FAILED` domain, with fresh records."""
    _ensure_pending_room(actor)
    with transaction.atomic():
        lock_name(domain.name)
        if _held_elsewhere(domain.name, domain.workspace_id):
            raise DomainUnavailableError()
        try:
            tokens = ses.create_identity(domain.name)
        except ses.SesUnavailableError as exc:
            raise SesUnavailableError() from exc
        updated = (
            Domain.objects.for_workspace(domain.workspace_id)
            .filter(pk=domain.pk, status=_S.FAILED)
            .update(status=_S.PENDING, dkim_tokens=list(tokens), updated_at=timezone.now())
        )
        if updated:
            _audit(
                domain,
                actor=actor,
                action="domain.status_changed",
                metadata={"from_status": _S.FAILED, "to_status": _S.PENDING},
            )
    domain.refresh_from_db()
    return domain


def verify_domain(*, workspace_id: uuid.UUID, actor: Any, domain_id: uuid.UUID) -> Domain:
    """The "verify" button: ask SES now and record the answer (rate-limited)."""
    domain = get_workspace_domain(workspace_id=workspace_id, domain_id=domain_id)
    _claim_check(domain)
    if domain.status == _S.FAILED:
        return _restart_failed(domain, actor=actor)
    try:
        state = ses.get_dkim_state(domain.name)
    except ses.SesUnavailableError as exc:
        raise SesUnavailableError() from exc
    return apply_dkim_state(domain, state, actor=actor)


def delete_domain(
    *, workspace_id: uuid.UUID, actor: Any, role: str | None, domain_id: uuid.UUID
) -> None:
    """Delete a domain at once (ADMIN/OWNER); queued mail then fails at the worker."""
    if role not in DELETE_ROLES:
        raise InsufficientRoleError(details={"required_roles": sorted(DELETE_ROLES)})
    domain = get_workspace_domain(workspace_id=workspace_id, domain_id=domain_id)
    _remove(domain, actor=actor, action="domain.deleted")


def release_by_staff(domain: Domain, *, staff_user: Any) -> None:
    """Platform staff free a name from Django Admin (ADR-0018, squatting)."""
    _remove(domain, actor=staff_user, action="domain.released", by_platform=True)


def _remove(domain: Domain, *, actor: Any, action: str, by_platform: bool = False) -> None:
    name = domain.name
    with transaction.atomic():
        metadata = {"status": domain.status}
        if by_platform:
            metadata["reason"] = "staff"
        _audit(domain, actor=actor, action=action, metadata=metadata, by_platform=by_platform)
        domain.delete()
        transaction.on_commit(lambda: enqueue_identity_cleanup(name))


def enqueue_identity_cleanup(name: str) -> None:
    """Queue the SES identity removal for `name` on the `maintenance` queue."""
    from apps.mail.features.domains.tasks import delete_ses_identity

    delete_ses_identity.delay(name)


def domain_may_send(*, workspace_id: Any, domain: str) -> bool:
    """Return True when `domain` is this workspace's domain in a state that sends (ADR-0016)."""
    return (
        Domain.objects.for_workspace(workspace_id)
        .filter(name=domain.lower(), status__in=Domain.SENDING_STATUSES)
        .exists()
    )
