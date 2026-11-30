from __future__ import annotations

import uuid
from datetime import timedelta

import pytest
from django.apps import apps
from django.db import models
from django.utils import timezone

from apps.accounts.models import (
    ApiKey,
    AuditEvent,
    User,
    Workspace,
    WorkspaceInvitation,
    WorkspaceMembership,
)
from core.tenancy import WorkspaceScopedMixin

TENANT_APP_LABELS = {"accounts", "mail", "billing"}


def test_workspace_scoping_bidirectional_metaprogramming() -> None:
    """Enforce WorkspaceScopedMixin <-> workspace FK invariants across domain apps."""
    scoped_models: list[type[WorkspaceScopedMixin]] = []

    for model in apps.get_models():
        if model._meta.app_label not in TENANT_APP_LABELS:
            continue

        is_scoped_subclass = issubclass(model, WorkspaceScopedMixin)
        workspace_fk = next(
            (
                field
                for field in model._meta.get_fields()
                if isinstance(field, models.ForeignKey)
                and field.name == "workspace"
                and field.related_model is Workspace
            ),
            None,
        )

        # Forward check: WorkspaceScopedMixin subclasses must declare a non-null workspace FK
        # and expose `.for_workspace()` on both manager and queryset.
        if issubclass(model, WorkspaceScopedMixin):
            assert workspace_fk is not None, f"{model.__name__} must declare a workspace FK."
            assert workspace_fk.null is False, f"{model.__name__}.workspace must be non-null."
            assert hasattr(model.objects, "for_workspace"), (
                f"{model.__name__}.objects must expose .for_workspace()."
            )
            assert hasattr(model.objects.get_queryset(), "for_workspace"), (
                f"{model.__name__} queryset must expose .for_workspace()."
            )
            scoped_models.append(model)

        # Reverse check: every domain model with a Workspace FK must inherit WorkspaceScopedMixin.
        if workspace_fk is not None:
            assert is_scoped_subclass, (
                f"{model.__name__} declares a Workspace FK without inheriting WorkspaceScopedMixin."
            )

    assert {
        WorkspaceMembership,
        WorkspaceInvitation,
        ApiKey,
        AuditEvent,
    }.issubset(set(scoped_models))


@pytest.mark.django_db
def test_for_workspace_isolates_tenant_rows() -> None:
    """`.for_workspace()` strictly partitions rows between Workspace A and Workspace B."""
    user_a = User.objects.create_user(email="owner-a@lakio.et", password="Password123!")
    user_b = User.objects.create_user(email="owner-b@lakio.et", password="Password123!")
    ws_a = Workspace.objects.create(name="Workspace A")
    ws_b = Workspace.objects.create(name="Workspace B")

    membership_a = WorkspaceMembership.objects.create(
        user=user_a,
        workspace=ws_a,
        role=WorkspaceMembership.Role.OWNER,
    )
    membership_b = WorkspaceMembership.objects.create(
        user=user_b,
        workspace=ws_b,
        role=WorkspaceMembership.Role.OWNER,
    )

    expires_at = timezone.now() + timedelta(days=7)
    invite_a = WorkspaceInvitation.objects.create(
        workspace=ws_a,
        email="dev-a@lakio.et",
        role=WorkspaceInvitation.Role.DEVELOPER,
        token_hash="a" * 64,
        expires_at=expires_at,
    )
    invite_b = WorkspaceInvitation.objects.create(
        workspace=ws_b,
        email="dev-b@lakio.et",
        role=WorkspaceInvitation.Role.DEVELOPER,
        token_hash="b" * 64,
        expires_at=expires_at,
    )

    key_a = ApiKey.objects.create(
        workspace=ws_a,
        name="Key A",
        environment=ApiKey.Environment.TEST,
        prefix="lk_test_11111111",
        key_hash="c" * 64,
        scopes=[ApiKey.Scope.SENDING_ACCESS],
    )
    key_b = ApiKey.objects.create(
        workspace=ws_b,
        name="Key B",
        environment=ApiKey.Environment.TEST,
        prefix="lk_test_22222222",
        key_hash="d" * 64,
        scopes=[ApiKey.Scope.SENDING_ACCESS],
    )

    audit_a = AuditEvent.objects.create(
        workspace=ws_a,
        actor=user_a,
        action="workspace.created",
        target_type="Workspace",
        target_id=ws_a.id,
    )
    audit_b = AuditEvent.objects.create(
        workspace=ws_b,
        actor=user_b,
        action="workspace.created",
        target_type="Workspace",
        target_id=ws_b.id,
    )

    pairs: list[tuple[type[WorkspaceScopedMixin], WorkspaceScopedMixin, WorkspaceScopedMixin]] = [
        (WorkspaceMembership, membership_a, membership_b),
        (WorkspaceInvitation, invite_a, invite_b),
        (ApiKey, key_a, key_b),
        (AuditEvent, audit_a, audit_b),
    ]

    for model, row_a, row_b in pairs:
        qs_by_instance = model.objects.for_workspace(ws_a)
        assert list(qs_by_instance.values_list("id", flat=True)) == [row_a.id]
        assert not qs_by_instance.filter(pk=row_b.id).exists()

        qs_by_uuid = model.objects.for_workspace(ws_a.id)
        assert list(qs_by_uuid.values_list("id", flat=True)) == [row_a.id]

        assert list(model.objects.for_workspace(uuid.uuid4())) == []
        assert list(model.objects.for_workspace(None)) == []
