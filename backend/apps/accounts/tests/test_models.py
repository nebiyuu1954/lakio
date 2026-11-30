from __future__ import annotations

from datetime import timedelta

import pytest
from django.db import IntegrityError, transaction
from django.db.models import ProtectedError
from django.utils import timezone

from apps.accounts.models import (
    ApiKey,
    AuditEvent,
    User,
    Workspace,
    WorkspaceInvitation,
    WorkspaceMembership,
)


@pytest.mark.django_db
def test_user_case_insensitive_email_normalization_and_uniqueness() -> None:
    """User emails normalize to lowercase and reject case-variant duplicates."""
    user = User.objects.create_user(email="  Abebe.K@Fintech.ET ", password="Password123!")
    assert user.email == "abebe.k@fintech.et"
    assert user.is_active is True
    assert user.is_staff is False
    assert user.is_superuser is False

    with pytest.raises(IntegrityError), transaction.atomic():
        User.objects.create_user(email="ABEBE.K@fintech.et", password="Password123!")

    superuser = User.objects.create_superuser(email="OPS@LAKIO.ET", password="Password123!")
    assert superuser.email == "ops@lakio.et"
    assert superuser.is_staff is True
    assert superuser.is_superuser is True


@pytest.mark.django_db
def test_workspace_lifecycle_disabled_and_writable_properties() -> None:
    """Workspace defaults to SANDBOX and disables general writes on SUSPENDED/ARCHIVED."""
    workspace = Workspace.objects.create(name="AddisPay OTP")
    assert workspace.status == Workspace.Status.SANDBOX
    assert workspace.suspended_reason is None
    assert workspace.billing_email is None
    assert workspace.is_disabled is False
    assert workspace.is_writable is True

    for active_like in (Workspace.Status.PENDING_REVIEW, Workspace.Status.ACTIVE):
        workspace.status = active_like
        assert workspace.is_disabled is False
        assert workspace.is_writable is True

    for disabled_like in (Workspace.Status.SUSPENDED, Workspace.Status.ARCHIVED):
        workspace.status = disabled_like
        assert workspace.is_disabled is True
        assert workspace.is_writable is False


@pytest.mark.django_db
def test_workspace_membership_single_owner_and_multiple_admins() -> None:
    """PostgreSQL enforces at most one OWNER and one role per (user, workspace)."""
    owner = User.objects.create_user(email="owner@lakio.et", password="Password123!")
    admin1 = User.objects.create_user(email="admin1@lakio.et", password="Password123!")
    admin2 = User.objects.create_user(email="admin2@lakio.et", password="Password123!")
    workspace = Workspace.objects.create(name="Laki Co")

    WorkspaceMembership.objects.create(
        user=owner,
        workspace=workspace,
        role=WorkspaceMembership.Role.OWNER,
    )
    WorkspaceMembership.objects.create(
        user=admin1,
        workspace=workspace,
        role=WorkspaceMembership.Role.ADMIN,
    )
    WorkspaceMembership.objects.create(
        user=admin2,
        workspace=workspace,
        role=WorkspaceMembership.Role.ADMIN,
    )

    with pytest.raises(IntegrityError), transaction.atomic():
        WorkspaceMembership.objects.create(
            user=admin1,
            workspace=workspace,
            role=WorkspaceMembership.Role.DEVELOPER,
        )

    other_user = User.objects.create_user(email="owner2@lakio.et", password="Password123!")
    with pytest.raises(IntegrityError), transaction.atomic():
        WorkspaceMembership.objects.create(
            user=other_user,
            workspace=workspace,
            role=WorkspaceMembership.Role.OWNER,
        )


@pytest.mark.django_db
def test_workspace_invitation_open_invite_partial_unique_constraint() -> None:
    """Open invites are case-insensitively unique per workspace until accepted/revoked."""
    workspace = Workspace.objects.create(name="Invites Co")
    expires_at = timezone.now() + timedelta(days=3)

    first = WorkspaceInvitation.objects.create(
        workspace=workspace,
        email="Selam@Company.ET",
        role=WorkspaceInvitation.Role.ACCOUNTANT,
        token_hash="1" * 64,
        expires_at=expires_at,
    )
    assert first.email == "selam@company.et"

    with pytest.raises(IntegrityError), transaction.atomic():
        WorkspaceInvitation.objects.create(
            workspace=workspace,
            email="SELAM@company.et",
            role=WorkspaceInvitation.Role.DEVELOPER,
            token_hash="2" * 64,
            expires_at=expires_at,
        )

    first.revoked_at = timezone.now()
    first.save(update_fields=["revoked_at"])

    replacement = WorkspaceInvitation.objects.create(
        workspace=workspace,
        email="selam@company.et",
        role=WorkspaceInvitation.Role.DEVELOPER,
        token_hash="3" * 64,
        expires_at=expires_at,
    )
    assert replacement.id != first.id


@pytest.mark.django_db
def test_api_key_non_unique_prefix_gin_scopes_and_is_active() -> None:
    """ApiKey allows duplicate display prefixes, enforces unique key_hash, and tracks state."""
    workspace = Workspace.objects.create(name="Keys Co")
    future = timezone.now() + timedelta(days=30)
    past = timezone.now() - timedelta(minutes=1)

    active_key = ApiKey.objects.create(
        workspace=workspace,
        name="Primary Live",
        environment=ApiKey.Environment.LIVE,
        pepper_version=1,
        prefix="lk_live_deadbeef",
        key_hash="a" * 64,
        scopes=[ApiKey.Scope.SENDING_ACCESS],
        expires_at=future,
    )
    duplicate_prefix_key = ApiKey.objects.create(
        workspace=workspace,
        name="Secondary Live",
        environment=ApiKey.Environment.LIVE,
        pepper_version=1,
        prefix="lk_live_deadbeef",
        key_hash="b" * 64,
        scopes=[ApiKey.Scope.FULL_ACCESS],
    )

    assert active_key.is_active() is True
    assert list(
        ApiKey.objects.for_workspace(workspace).filter(
            scopes__contains=[ApiKey.Scope.SENDING_ACCESS]
        )
    ) == [active_key]

    with pytest.raises(IntegrityError), transaction.atomic():
        ApiKey.objects.create(
            workspace=workspace,
            name="Colliding Hash",
            prefix="lk_live_12345678",
            key_hash="a" * 64,
            scopes=[ApiKey.Scope.SENDING_ACCESS],
        )

    duplicate_prefix_key.revoked_at = timezone.now()
    assert duplicate_prefix_key.is_active() is False

    active_key.expires_at = past
    assert active_key.is_active() is False


@pytest.mark.django_db
def test_audit_event_protects_workspace_and_preserves_on_actor_delete() -> None:
    """AuditEvent blocks hard Workspace deletion (PROTECT) and keeps rows if actor is deleted."""
    actor = User.objects.create_user(email="actor@lakio.et", password="Password123!")
    workspace = Workspace.objects.create(name="Audit Co")

    event = AuditEvent.objects.create(
        workspace=workspace,
        actor=actor,
        action="api_key.created",
        target_type="ApiKey",
        metadata={"prefix": "lk_test_12345678"},
    )

    with pytest.raises(ProtectedError):
        workspace.delete()

    actor.delete()
    event.refresh_from_db()
    assert event.actor is None
    assert event.workspace_id == workspace.id
