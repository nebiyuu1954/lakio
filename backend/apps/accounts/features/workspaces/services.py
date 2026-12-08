from __future__ import annotations

import uuid
from typing import Any

from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from rest_framework import status
from rest_framework.exceptions import NotFound

from apps.accounts.features.audit.services import record_audit_event
from apps.accounts.models import (
    ApiKey,
    User,
    Workspace,
    WorkspaceInvitation,
    WorkspaceMembership,
)
from core.exceptions import DomainError

_UNSET = object()


class SuspendedWorkspaceExistsError(DomainError):
    """Raised when a user holding a SUSPENDED workspace attempts to create another."""

    default_code = "SUSPENDED_WORKSPACE_EXISTS"
    default_message = (
        "Cannot create a new workspace while another workspace you belong to is suspended."
    )
    status_code = status.HTTP_403_FORBIDDEN


class InvalidWorkspaceTransitionError(DomainError):
    """Raised when a workspace lifecycle state transition is invalid."""

    default_code = "INVALID_WORKSPACE_STATE"
    default_message = "Workspace cannot perform this action in its current state."
    status_code = status.HTTP_409_CONFLICT


class OwnerProtectionError(DomainError):
    """Raised when an operation attempts to demote or remove the workspace OWNER directly."""

    default_code = "OWNER_TRANSFER_REQUIRED"
    default_message = (
        "Cannot modify or remove the workspace owner. Transfer ownership or archive first."
    )
    status_code = status.HTTP_409_CONFLICT


class OwnershipTransferError(DomainError):
    """Raised when workspace ownership transfer preconditions fail."""

    default_code = "OWNERSHIP_TRANSFER_INVALID"
    default_message = "Ownership cannot be transferred to the specified member."
    status_code = status.HTTP_400_BAD_REQUEST


def _normalize_optional_email(email: str | None) -> str | None:
    if email is None:
        return None
    cleaned = email.strip().lower()
    return cleaned or None


def create_workspace(
    *,
    user: User,
    name: str,
    billing_email: str | None = None,
) -> Workspace:
    """Create a SANDBOX workspace + OWNER membership atomically, blocking suspended users."""
    if WorkspaceMembership.objects.filter(
        user=user,
        workspace__status=Workspace.Status.SUSPENDED,
    ).exists():
        raise SuspendedWorkspaceExistsError()

    cleaned_name = name.strip()
    normalized_billing = _normalize_optional_email(billing_email)

    with transaction.atomic():
        workspace = Workspace.objects.create(
            name=cleaned_name,
            billing_email=normalized_billing,
            status=Workspace.Status.SANDBOX,
        )
        WorkspaceMembership.objects.create(
            workspace=workspace,
            user=user,
            role=WorkspaceMembership.Role.OWNER,
            created_by=user,
        )
        record_audit_event(
            workspace_id=workspace.id,
            actor=user,
            action="workspace.created",
            target_type="Workspace",
            target_id=workspace.id,
            metadata={"name": workspace.name, "status": workspace.status},
        )
    return workspace


def update_workspace(
    *,
    workspace_id: uuid.UUID,
    actor: User,
    name: str | object = _UNSET,
    billing_email: str | object | None = _UNSET,
) -> Workspace:
    """Update workspace settings and record an audit event atomically."""
    with transaction.atomic():
        workspace = Workspace.objects.select_for_update().get(pk=workspace_id)
        changed_fields: list[str] = []
        changes: dict[str, dict[str, str | None]] = {}

        if name is not _UNSET:
            assert isinstance(name, str)
            cleaned_name = name.strip()
            if cleaned_name != workspace.name:
                changes["name"] = {"from": workspace.name, "to": cleaned_name}
                workspace.name = cleaned_name
                changed_fields.append("name")

        if billing_email is not _UNSET:
            normalized = _normalize_optional_email(
                billing_email if isinstance(billing_email, str) else None
            )
            if normalized != workspace.billing_email:
                changes["billing_email"] = {"from": workspace.billing_email, "to": normalized}
                workspace.billing_email = normalized
                changed_fields.append("billing_email")

        if changed_fields:
            workspace.save(update_fields=[*changed_fields, "updated_at"])
            record_audit_event(
                workspace_id=workspace.id,
                actor=actor,
                action="workspace.updated",
                target_type="Workspace",
                target_id=workspace.id,
                metadata={
                    "changed_fields": changed_fields,
                    "name": workspace.name,
                    "changes": changes,
                },
            )
    return workspace


# Staff review decisions, keyed by (status before, status after).
_REVIEW_DECISIONS: dict[tuple[str, str], str] = {
    (Workspace.Status.PENDING_REVIEW, Workspace.Status.ACTIVE): "workspace.review_approved",
    # Staff may also take a workspace live before its owner asks.
    (Workspace.Status.SANDBOX, Workspace.Status.ACTIVE): "workspace.review_approved",
    (Workspace.Status.PENDING_REVIEW, Workspace.Status.SANDBOX): "workspace.review_rejected",
}


def record_staff_review_decision(
    *,
    workspace_id: uuid.UUID,
    staff_user: User,
    from_status: str,
    to_status: str,
) -> bool:
    """Log a go-live approval or rejection made by Lakio staff (call inside a transaction).

    Returns False, logging nothing, when the status change is not a review decision.
    The M5 go-live review screen will call this too.
    """
    action = _REVIEW_DECISIONS.get((from_status, to_status))
    if action is None:
        return False
    record_audit_event(
        workspace_id=workspace_id,
        actor=staff_user,
        action=action,
        target_type="Workspace",
        target_id=workspace_id,
        metadata={"from_status": from_status, "to_status": to_status},
        by_platform=True,
    )
    return True


def submit_workspace_for_review(*, workspace_id: uuid.UUID, actor: User) -> Workspace:
    """Transition a SANDBOX workspace to PENDING_REVIEW."""
    with transaction.atomic():
        workspace = Workspace.objects.select_for_update().get(pk=workspace_id)
        if workspace.status != Workspace.Status.SANDBOX:
            raise InvalidWorkspaceTransitionError(
                "Only SANDBOX workspaces can be submitted for production review."
            )
        workspace.status = Workspace.Status.PENDING_REVIEW
        workspace.save(update_fields=["status", "updated_at"])
        record_audit_event(
            workspace_id=workspace.id,
            actor=actor,
            action="workspace.review_submitted",
            target_type="Workspace",
            target_id=workspace.id,
            metadata={"from_status": Workspace.Status.SANDBOX, "to_status": workspace.status},
        )
    return workspace


def archive_workspace(
    *,
    workspace_id: uuid.UUID,
    actor: User,
) -> tuple[Workspace, int, int]:
    """Soft-close workspace into ARCHIVED, revoking all active keys and open invites."""
    with transaction.atomic():
        workspace = Workspace.objects.select_for_update().get(pk=workspace_id)
        if workspace.status == Workspace.Status.ARCHIVED:
            raise InvalidWorkspaceTransitionError("Workspace is already archived.")

        previous_status = workspace.status
        now = timezone.now()

        revoked_keys_count = (
            ApiKey.objects.for_workspace(workspace_id)
            .filter(revoked_at__isnull=True)
            .update(revoked_at=now, revoked_by=actor, updated_at=now)
        )
        revoked_invites_count = (
            WorkspaceInvitation.objects.for_workspace(workspace_id)
            .filter(accepted_at__isnull=True, revoked_at__isnull=True)
            .update(revoked_at=now)
        )

        workspace.status = Workspace.Status.ARCHIVED
        workspace.save(update_fields=["status", "updated_at"])

        record_audit_event(
            workspace_id=workspace.id,
            actor=actor,
            action="workspace.archived",
            target_type="Workspace",
            target_id=workspace.id,
            metadata={
                "previous_status": previous_status,
                "revoked_api_keys_count": revoked_keys_count,
                "revoked_invitations_count": revoked_invites_count,
            },
        )
    return workspace, revoked_keys_count, revoked_invites_count


def transfer_workspace_ownership(
    *,
    workspace_id: uuid.UUID,
    actor: User,
    target_member_id: uuid.UUID,
) -> tuple[WorkspaceMembership, WorkspaceMembership]:
    """Transfer OWNER role atomically using deterministic row locking."""
    with transaction.atomic():
        locked = list(
            WorkspaceMembership.objects.for_workspace(workspace_id)
            .select_for_update()
            .filter(
                Q(user=actor, role=WorkspaceMembership.Role.OWNER) | Q(id=target_member_id),
            )
            .order_by("id")
        )

        current_owner: WorkspaceMembership | None = None
        target: WorkspaceMembership | None = None
        for membership in locked:
            if membership.id == target_member_id:
                target = membership
            if membership.user_id == actor.id and membership.role == WorkspaceMembership.Role.OWNER:
                current_owner = membership

        if target is None:
            raise NotFound("Member not found.")
        if current_owner is None:
            raise OwnershipTransferError("Caller is not the current workspace owner.")
        if target.id == current_owner.id:
            raise OwnershipTransferError("Target member is already the workspace owner.")

        # Demote outgoing OWNER before promoting target to satisfy uniq_workspace_single_owner.
        current_owner.role = WorkspaceMembership.Role.ADMIN
        current_owner.save(update_fields=["role", "updated_at"])

        target.role = WorkspaceMembership.Role.OWNER
        target.save(update_fields=["role", "updated_at"])

        # The outgoing owner's demotion is its own role change, logged just before the
        # transfer so the transfer reads first in the newest-first history.
        record_audit_event(
            workspace_id=workspace_id,
            actor=actor,
            action="member.role_updated",
            target_type="WorkspaceMembership",
            target_id=current_owner.id,
            metadata={
                "user_id": str(actor.id),
                "email": actor.email,
                "old_role": WorkspaceMembership.Role.OWNER,
                "new_role": WorkspaceMembership.Role.ADMIN,
                # Lets the dashboard show this row as part of the transfer above it.
                "reason": "ownership_transferred",
            },
        )
        record_audit_event(
            workspace_id=workspace_id,
            actor=actor,
            action="workspace.ownership_transferred",
            target_type="WorkspaceMembership",
            target_id=target.id,
            metadata={
                "from_user_id": str(actor.id),
                "from_email": actor.email,
                "to_user_id": str(target.user_id),
                "to_email": target.user.email,
            },
        )
    return current_owner, target


def update_member_role(
    *,
    workspace_id: uuid.UUID,
    actor: User,
    member_id: uuid.UUID,
    new_role: str,
) -> WorkspaceMembership:
    """Update a non-OWNER member's RBAC role inside `workspace_id`."""
    with transaction.atomic():
        member = (
            WorkspaceMembership.objects.for_workspace(workspace_id)
            .select_related("user")
            .select_for_update()
            .filter(id=member_id)
            .first()
        )
        if member is None:
            raise NotFound("Member not found.")
        if member.role == WorkspaceMembership.Role.OWNER:
            raise OwnerProtectionError()
        if member.user_id == actor.id:
            raise DomainError(
                "You cannot change your own role.",
                code="SELF_ROLE_CHANGE_NOT_ALLOWED",
                status_code=status.HTTP_403_FORBIDDEN,
            )

        old_role = member.role
        if old_role != new_role:
            member.role = new_role
            member.save(update_fields=["role", "updated_at"])
            record_audit_event(
                workspace_id=workspace_id,
                actor=actor,
                action="member.role_updated",
                target_type="WorkspaceMembership",
                target_id=member.id,
                metadata={
                    "user_id": str(member.user_id),
                    "email": member.user.email,
                    "old_role": old_role,
                    "new_role": new_role,
                },
            )
    assert isinstance(member, WorkspaceMembership)
    return member


def remove_workspace_member(
    *,
    workspace_id: uuid.UUID,
    actor: User,
    member_id: uuid.UUID,
    revoke_key_ids: list[uuid.UUID] | None = None,
) -> tuple[uuid.UUID, list[uuid.UUID]]:
    """Remove a non-OWNER member and optionally revoke chosen creator-linked active keys."""
    unique_key_ids = list(dict.fromkeys(revoke_key_ids or []))

    with transaction.atomic():
        member = (
            WorkspaceMembership.objects.for_workspace(workspace_id)
            .select_related("user")
            .select_for_update(of=("self",))
            .filter(id=member_id)
            .first()
        )
        if member is None:
            raise NotFound("Member not found.")
        if member.role == WorkspaceMembership.Role.OWNER:
            raise OwnerProtectionError()
        if member.user_id == actor.id:
            raise DomainError(
                "You cannot remove yourself from the workspace.",
                code="SELF_REMOVAL_NOT_ALLOWED",
                status_code=status.HTTP_403_FORBIDDEN,
            )

        revoked_ids: list[uuid.UUID] = []
        if unique_key_ids:
            keys = list(
                ApiKey.objects.for_workspace(workspace_id)
                .select_for_update()
                .filter(
                    id__in=unique_key_ids,
                    created_by_id=member.user_id,
                    revoked_at__isnull=True,
                )
            )
            if len(keys) != len(unique_key_ids):
                # Return 404 when any supplied key ID does not belong to this workspace/member.
                raise NotFound("One or more API keys were not found for this member.")

            now = timezone.now()
            key_map: dict[uuid.UUID, Any] = {k.id: k for k in keys}
            for key_id in unique_key_ids:
                key_obj = key_map[key_id]
                key_obj.revoked_at = now
                key_obj.revoked_by = actor
                key_obj.save(update_fields=["revoked_at", "revoked_by", "updated_at"])
                revoked_ids.append(key_id)

        removed_id = member.id
        removed_user_id = member.user_id
        removed_email = member.user.email
        member.delete()

        record_audit_event(
            workspace_id=workspace_id,
            actor=actor,
            action="member.removed",
            target_type="WorkspaceMembership",
            target_id=removed_id,
            metadata={
                "removed_user_id": str(removed_user_id),
                "email": removed_email,
                "revoked_key_ids": [str(kid) for kid in revoked_ids],
            },
        )
    return removed_id, revoked_ids
