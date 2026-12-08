from __future__ import annotations

import secrets
import uuid
from datetime import timedelta

from django.conf import settings
from django.core.mail import send_mail
from django.db import IntegrityError, transaction
from django.utils import timezone
from rest_framework import status
from rest_framework.exceptions import NotFound

from apps.accounts.features.audit.services import record_audit_event
from apps.accounts.models import (
    User,
    Workspace,
    WorkspaceInvitation,
    WorkspaceMembership,
)
from apps.accounts.models.user import UserManager
from apps.accounts.permissions import WorkspaceDisabledError
from core.crypto import get_active_peppers, get_current_pepper, hmac_sha256_hex
from core.exceptions import DomainError


class InvitationAlreadyOpenError(DomainError):
    """Raised when creating an invite while an unexpired open invite exists for that email."""

    default_code = "INVITATION_ALREADY_OPEN"
    default_message = "An active invitation already exists for this email in this workspace."
    status_code = status.HTTP_409_CONFLICT


class AlreadyWorkspaceMemberError(DomainError):
    """Raised when the invited email already belongs to the target workspace."""

    default_code = "ALREADY_WORKSPACE_MEMBER"
    default_message = "User is already a member of this workspace."
    status_code = status.HTTP_409_CONFLICT


class InvitationEmailMismatchError(DomainError):
    """Raised when the authenticated user's email differs from the invitation recipient."""

    default_code = "INVITATION_EMAIL_MISMATCH"
    default_message = "This invitation was issued to a different email address."
    status_code = status.HTTP_403_FORBIDDEN


class InvalidInvitationTokenError(DomainError):
    """Raised when an invitation token is invalid, revoked, already used, or expired."""

    default_code = "INVALID_INVITATION_TOKEN"
    default_message = "Invitation link is invalid or has expired."
    status_code = status.HTTP_400_BAD_REQUEST


def build_invitation_url(raw_token: str) -> str:
    """Build the frontend acceptance link carrying the single-use raw invitation token."""
    base_url = settings.FRONTEND_URL.rstrip("/")
    return f"{base_url}/accept-invite?token={raw_token}"


def _send_invitation_email(
    *,
    recipient_email: str,
    workspace_name: str,
    role: str,
    raw_token: str,
) -> None:
    invite_url = build_invitation_url(raw_token)
    send_mail(
        subject=f"You were invited to join {workspace_name} on Lakio",
        message=(
            f"You have been invited to join {workspace_name} as {role}.\n\n"
            f"Accept your invitation using this link:\n{invite_url}\n"
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[recipient_email],
        fail_silently=False,
    )


def create_invitation(
    *,
    workspace_id: uuid.UUID,
    actor: User,
    email: str,
    role: str,
) -> WorkspaceInvitation:
    """Issue a single-use HMAC-hashed workspace invitation and email it on commit."""
    normalized_email = UserManager.normalize_email(email)

    with transaction.atomic():
        if (
            WorkspaceMembership.objects.for_workspace(workspace_id)
            .filter(user__email__iexact=normalized_email)
            .exists()
        ):
            raise AlreadyWorkspaceMemberError()

        now = timezone.now()
        # Expire stale open invites inside the same transaction so partial-unique re-invites work.
        WorkspaceInvitation.objects.for_workspace(workspace_id).filter(
            email__iexact=normalized_email,
            accepted_at__isnull=True,
            revoked_at__isnull=True,
            expires_at__lte=now,
        ).update(revoked_at=now)

        if (
            WorkspaceInvitation.objects.for_workspace(workspace_id)
            .filter(
                email__iexact=normalized_email,
                accepted_at__isnull=True,
                revoked_at__isnull=True,
            )
            .exists()
        ):
            raise InvitationAlreadyOpenError(
                f"An active invitation already exists for {normalized_email} in this workspace.",
                details={"email": normalized_email},
            )

        raw_token = secrets.token_urlsafe(32)
        _, pepper = get_current_pepper()
        token_hash = hmac_sha256_hex(raw_token, pepper)
        expires_at = now + timedelta(days=int(settings.INVITATION_TTL_DAYS))

        try:
            invitation = WorkspaceInvitation.objects.create(
                workspace_id=workspace_id,
                email=normalized_email,
                role=role,
                token_hash=token_hash,
                invited_by=actor,
                expires_at=expires_at,
            )
        except IntegrityError as exc:
            raise InvitationAlreadyOpenError(
                f"An active invitation already exists for {normalized_email} in this workspace.",
                details={"email": normalized_email},
            ) from exc

        workspace_name = Workspace.objects.only("name").get(pk=workspace_id).name
        record_audit_event(
            workspace_id=workspace_id,
            actor=actor,
            action="invitation.created",
            target_type="WorkspaceInvitation",
            target_id=invitation.id,
            metadata={"email": normalized_email, "role": role},
        )
        transaction.on_commit(
            lambda: _send_invitation_email(
                recipient_email=normalized_email,
                workspace_name=workspace_name,
                role=role,
                raw_token=raw_token,
            )
        )
    assert isinstance(invitation, WorkspaceInvitation)
    return invitation


def revoke_invitation(
    *,
    workspace_id: uuid.UUID,
    actor: User,
    invitation_id: uuid.UUID,
) -> WorkspaceInvitation:
    """Revoke a pending invitation inside `workspace_id` (`404` on foreign IDs)."""
    with transaction.atomic():
        invitation = (
            WorkspaceInvitation.objects.for_workspace(workspace_id)
            .select_for_update()
            .filter(id=invitation_id)
            .first()
        )
        if invitation is None:
            raise NotFound("Invitation not found.")
        if invitation.accepted_at is not None:
            raise DomainError(
                "Invitation has already been accepted.",
                code="INVITATION_ALREADY_ACCEPTED",
                status_code=status.HTTP_409_CONFLICT,
            )

        if invitation.revoked_at is None:
            invitation.revoked_at = timezone.now()
            invitation.save(update_fields=["revoked_at"])
            record_audit_event(
                workspace_id=workspace_id,
                actor=actor,
                action="invitation.revoked",
                target_type="WorkspaceInvitation",
                target_id=invitation.id,
                metadata={"email": invitation.email, "role": invitation.role},
            )
    assert isinstance(invitation, WorkspaceInvitation)
    return invitation


def accept_invitation(
    *,
    user: User,
    raw_token: str,
) -> tuple[WorkspaceInvitation, Workspace, WorkspaceMembership]:
    """Validate token hash, expiry, workspace status, and email binding to join a workspace."""
    if user.email_verified_at is None:
        raise DomainError(
            "Please verify your email address before accepting a workspace invitation.",
            code="EMAIL_NOT_VERIFIED",
            status_code=status.HTTP_403_FORBIDDEN,
        )

    cleaned_token = raw_token.strip()
    if not cleaned_token:
        raise InvalidInvitationTokenError()

    candidate_hashes = [
        hmac_sha256_hex(cleaned_token, pepper) for pepper in get_active_peppers().values()
    ]

    with transaction.atomic():
        invitation = (
            WorkspaceInvitation.objects.select_related("workspace")
            .select_for_update()
            .filter(token_hash__in=candidate_hashes)
            .first()
        )
        if (
            invitation is None
            or invitation.accepted_at is not None
            or invitation.revoked_at is not None
        ):
            raise InvalidInvitationTokenError()

        now = timezone.now()
        if invitation.expires_at <= now:
            invitation.revoked_at = now
            invitation.save(update_fields=["revoked_at"])
            raise InvalidInvitationTokenError("Invitation link is invalid or has expired.")

        user_email = UserManager.normalize_email(user.email)
        invite_email = UserManager.normalize_email(invitation.email)
        if user_email != invite_email:
            raise InvitationEmailMismatchError()

        workspace = invitation.workspace
        if workspace.is_disabled:
            raise WorkspaceDisabledError(
                details={
                    "status": workspace.status,
                    "suspended_reason": workspace.suspended_reason,
                },
            )

        if WorkspaceMembership.objects.for_workspace(workspace.id).filter(user=user).exists():
            raise AlreadyWorkspaceMemberError()

        membership = WorkspaceMembership.objects.create(
            workspace=workspace,
            user=user,
            role=invitation.role,
            created_by=invitation.invited_by,
        )
        invitation.accepted_at = now
        invitation.save(update_fields=["accepted_at"])

        record_audit_event(
            workspace_id=workspace.id,
            actor=user,
            action="invitation.accepted",
            target_type="WorkspaceInvitation",
            target_id=invitation.id,
            metadata={"email": invite_email, "role": invitation.role},
        )
    return invitation, workspace, membership
