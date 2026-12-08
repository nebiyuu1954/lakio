from __future__ import annotations

from typing import Any

import pytest
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.features.audit.services import record_audit_event
from apps.accounts.models import AuditEvent, User, Workspace, WorkspaceMembership


def _csrf_client() -> APIClient:
    return APIClient(enforce_csrf_checks=True)


def _make_verified_user(email: str, password: str = "StrongPassword123!") -> User:
    user = User.objects.create_user(email=email, password=password)
    user.email_verified_at = timezone.now()
    user.save(update_fields=["email_verified_at", "updated_at"])
    return user


def _login_client(email: str, password: str = "StrongPassword123!") -> APIClient:
    client = _csrf_client()
    csrf = client.get("/api/auth/csrf")
    assert csrf.status_code == 200
    resp = client.post(
        "/api/auth/login",
        data={"email": email, "password": password},
        format="json",
        headers={"X-CSRFToken": client.cookies["csrftoken"].value},
    )
    assert resp.status_code == 200
    return client


@pytest.mark.django_db
def test_audit_events_pagination_filters_sanitization_and_rbac() -> None:
    """Audit endpoint paginates cleanly, enforces OWNER/ADMIN RBAC, and strips secret keys."""
    owner = _make_verified_user("owner.audit@fintech.et")
    admin = _make_verified_user("admin.audit@fintech.et")
    dev = _make_verified_user("dev.audit@fintech.et")
    acct = _make_verified_user("acct.audit@fintech.et")
    outsider = _make_verified_user("outsider.audit@fintech.et")

    ws = Workspace.objects.create(name="Audit Org")
    WorkspaceMembership.objects.create(
        workspace=ws, user=owner, role=WorkspaceMembership.Role.OWNER
    )
    WorkspaceMembership.objects.create(
        workspace=ws, user=admin, role=WorkspaceMembership.Role.ADMIN
    )
    WorkspaceMembership.objects.create(
        workspace=ws,
        user=dev,
        role=WorkspaceMembership.Role.DEVELOPER,
    )
    WorkspaceMembership.objects.create(
        workspace=ws,
        user=acct,
        role=WorkspaceMembership.Role.ACCOUNTANT,
    )

    for idx in range(3):
        record_audit_event(
            workspace_id=ws.id,
            actor=owner,
            action="workspace.updated" if idx < 2 else "member.role_updated",
            target_type="Workspace" if idx < 2 else "WorkspaceMembership",
            metadata={
                "step": idx,
                "token": "should-never-persist",
                "password": "should-never-persist",
            },
        )

    # Confirm secret-like keys are stripped before saving.
    stored = AuditEvent.objects.for_workspace(ws.id).first()
    assert stored is not None
    assert "token" not in stored.metadata
    assert "password" not in stored.metadata
    assert "step" in stored.metadata

    # OWNER and ADMIN can read paginated audit events.
    admin_client = _login_client("admin.audit@fintech.et")
    page1: Any = admin_client.get(f"/api/workspaces/{ws.id}/audit-events?page=1&page_size=2")
    assert page1.status_code == 200
    payload1 = page1.json()
    assert payload1["count"] == 3
    assert payload1["next"] is not None
    assert payload1["previous"] is None
    assert len(payload1["results"]) == 2
    assert payload1["results"][0]["action"] == "member.role_updated"
    assert payload1["results"][0]["actor_email"] == "owner.audit@fintech.et"

    page2 = admin_client.get(f"/api/workspaces/{ws.id}/audit-events?page=2&page_size=2")
    assert page2.status_code == 200
    assert len(page2.json()["results"]) == 1

    filtered = admin_client.get(
        f"/api/workspaces/{ws.id}/audit-events?action=workspace.updated&target_type=Workspace"
    )
    assert filtered.status_code == 200
    assert filtered.json()["count"] == 2

    # Non-admin roles get 403; non-members get 404.
    assert (
        _login_client("dev.audit@fintech.et")
        .get(f"/api/workspaces/{ws.id}/audit-events")
        .status_code
        == 403
    )
    assert (
        _login_client("acct.audit@fintech.et")
        .get(f"/api/workspaces/{ws.id}/audit-events")
        .status_code
        == 403
    )
    assert (
        _login_client(outsider.email).get(f"/api/workspaces/{ws.id}/audit-events").status_code
        == 404
    )


@pytest.mark.django_db
def test_audit_events_keep_readable_names_after_people_leave() -> None:
    """Events save emails, key names, and roles when they happen, so history stays readable."""
    from apps.accounts.features.api_keys.services import create_api_key, revoke_api_key
    from apps.accounts.features.invitations.services import create_invitation, revoke_invitation
    from apps.accounts.features.workspaces.services import (
        remove_workspace_member,
        transfer_workspace_ownership,
        update_member_role,
        update_workspace,
    )

    owner = _make_verified_user("owner.names@fintech.et")
    abel = _make_verified_user("abel.names@fintech.et")
    meron = _make_verified_user("meron.names@fintech.et")
    ws = Workspace.objects.create(name="Names Org")
    WorkspaceMembership.objects.create(
        workspace=ws, user=owner, role=WorkspaceMembership.Role.OWNER
    )
    abel_m = WorkspaceMembership.objects.create(
        workspace=ws, user=abel, role=WorkspaceMembership.Role.DEVELOPER
    )
    meron_m = WorkspaceMembership.objects.create(
        workspace=ws, user=meron, role=WorkspaceMembership.Role.ADMIN
    )

    key, _raw = create_api_key(
        workspace_id=ws.id,
        actor=owner,
        role=WorkspaceMembership.Role.OWNER,
        name="Production",
        environment="TEST",
        scopes=["sending_access"],
    )
    revoke_api_key(
        workspace_id=ws.id, actor=owner, role=WorkspaceMembership.Role.OWNER, key_id=key.id
    )
    invitation = create_invitation(
        workspace_id=ws.id,
        actor=owner,
        email="guest.names@fintech.et",
        role=WorkspaceMembership.Role.VIEWER,
    )
    revoke_invitation(workspace_id=ws.id, actor=owner, invitation_id=invitation.id)
    update_workspace(workspace_id=ws.id, actor=owner, name="Names Org Renamed")
    update_member_role(
        workspace_id=ws.id,
        actor=owner,
        member_id=abel_m.id,
        new_role=WorkspaceMembership.Role.ADMIN,
    )
    remove_workspace_member(workspace_id=ws.id, actor=owner, member_id=abel_m.id)
    transfer_workspace_ownership(workspace_id=ws.id, actor=owner, target_member_id=meron_m.id)

    # Abel has left; deleting his account must not erase who the history was about.
    abel.delete()

    def metadata_for(action: str) -> dict[str, Any]:
        event = AuditEvent.objects.for_workspace(ws.id).get(action=action)
        return dict(event.metadata)

    assert metadata_for("api_key.created")["name"] == "Production"
    assert metadata_for("api_key.revoked")["name"] == "Production"
    assert metadata_for("invitation.revoked")["role"] == WorkspaceMembership.Role.VIEWER
    assert metadata_for("workspace.updated")["name"] == "Names Org Renamed"
    assert metadata_for("workspace.updated")["changes"] == {
        "name": {"from": "Names Org", "to": "Names Org Renamed"}
    }
    role_changes = {
        e.metadata["email"]: e.metadata
        for e in AuditEvent.objects.for_workspace(ws.id).filter(action="member.role_updated")
    }
    role_change = role_changes["abel.names@fintech.et"]
    assert (role_change["old_role"], role_change["new_role"]) == ("DEVELOPER", "ADMIN")
    assert metadata_for("member.removed")["email"] == "abel.names@fintech.et"
    transfer = metadata_for("workspace.ownership_transferred")
    assert transfer["from_email"] == "owner.names@fintech.et"
    assert transfer["to_email"] == "meron.names@fintech.et"
    # The outgoing owner's drop to Admin is logged as its own role change.
    demotion = role_changes["owner.names@fintech.et"]
    assert (demotion["old_role"], demotion["new_role"]) == ("OWNER", "ADMIN")
    assert demotion["reason"] == "ownership_transferred"
    newest_two = list(
        AuditEvent.objects.for_workspace(ws.id)
        .order_by("-created_at", "-id")
        .values_list("action", flat=True)[:2]
    )
    assert newest_two == ["workspace.ownership_transferred", "member.role_updated"]


@pytest.mark.django_db
def test_audit_events_keep_the_actor_email_after_the_actor_is_deleted() -> None:
    """The Who column still names the person after their account is deleted."""
    owner = _make_verified_user("owner.who@fintech.et")
    leaver = _make_verified_user("leaver.who@fintech.et")
    ws = Workspace.objects.create(name="Who Org")
    WorkspaceMembership.objects.create(
        workspace=ws, user=owner, role=WorkspaceMembership.Role.OWNER
    )
    record_audit_event(
        workspace_id=ws.id, actor=leaver, action="invitation.accepted", target_type="Invite"
    )
    leaver.delete()

    client = APIClient()
    client.force_authenticate(user=owner)
    response = client.get(f"/api/workspaces/{ws.id}/audit-events")

    assert response.status_code == 200
    row = response.json()["results"][0]
    assert row["actor_id"] is None
    assert row["actor_email"] == "leaver.who@fintech.et"


@pytest.mark.django_db
def test_backfill_fills_readable_names_into_older_events() -> None:
    """Events saved before names were kept get them from people and keys that still exist."""
    from importlib import import_module

    from django.apps import apps as django_apps

    from apps.accounts.features.api_keys.services import create_api_key

    backfill = import_module(
        "apps.accounts.migrations.0002_audit_actor_email"
    ).backfill_readable_names

    owner = _make_verified_user("owner.old@fintech.et")
    member = _make_verified_user("member.old@fintech.et")
    ws = Workspace.objects.create(name="Old Org")
    WorkspaceMembership.objects.create(
        workspace=ws, user=owner, role=WorkspaceMembership.Role.OWNER
    )
    key, _raw = create_api_key(
        workspace_id=ws.id,
        actor=owner,
        role=WorkspaceMembership.Role.OWNER,
        name="Old key",
        environment="TEST",
        scopes=["sending_access"],
    )
    # Rows shaped like the ones saved before names were kept.
    AuditEvent.objects.for_workspace(ws.id).update(actor_email="", metadata={"prefix": key.prefix})
    AuditEvent.objects.create(
        workspace=ws,
        actor=owner,
        action="workspace.ownership_transferred",
        target_type="WorkspaceMembership",
        metadata={"from_user_id": str(owner.id), "to_user_id": str(member.id)},
    )
    AuditEvent.objects.create(
        workspace=ws,
        actor=None,
        action="invitation.accepted",
        target_type="WorkspaceInvitation",
        metadata={"email": "gone.old@fintech.et", "role": "DEVELOPER"},
    )

    backfill(django_apps, None)

    events = {e.action: e for e in AuditEvent.objects.for_workspace(ws.id)}
    assert events["api_key.created"].actor_email == "owner.old@fintech.et"
    assert events["api_key.created"].metadata["name"] == "Old key"
    transfer = events["workspace.ownership_transferred"].metadata
    assert (transfer["from_email"], transfer["to_email"]) == (
        "owner.old@fintech.et",
        "member.old@fintech.et",
    )
    assert events["invitation.accepted"].actor_email == "gone.old@fintech.et"


@pytest.mark.django_db
def test_audit_events_filter_by_readable_category() -> None:
    """`category` groups actions the way the dashboard filter names them."""
    owner = _make_verified_user("owner.category@fintech.et")
    ws = Workspace.objects.create(name="Category Org")
    WorkspaceMembership.objects.create(
        workspace=ws, user=owner, role=WorkspaceMembership.Role.OWNER
    )
    for action in (
        "workspace.created",
        "workspace.ownership_transferred",
        "member.role_updated",
        "api_key.created",
        "invitation.accepted",
    ):
        record_audit_event(workspace_id=ws.id, actor=owner, action=action, target_type="X")

    client = _login_client("owner.category@fintech.et")
    url = f"/api/workspaces/{ws.id}/audit-events"

    def actions_for(category: str) -> set[str]:
        resp = client.get(url, {"category": category})
        assert resp.status_code == 200
        return {row["action"] for row in resp.json()["results"]}

    assert actions_for("team") == {"member.role_updated", "workspace.ownership_transferred"}
    assert actions_for("api_keys") == {"api_key.created"}
    assert actions_for("invitations") == {"invitation.accepted"}
    assert actions_for("workspace") == {"workspace.created"}

    bad = client.get(url, {"category": "everything"})
    assert bad.status_code == 400
    assert bad.json()["code"] == "VALIDATION_ERROR"


def _staff_approve_in_admin(ws: Workspace, new_status: str, staff_email: str) -> None:
    """Change a workspace's status through the real Django Admin form, as Lakio staff would."""
    from django.test import Client

    staff = User.objects.create_superuser(email=staff_email, password="StrongPassword123!")
    client = Client()
    client.force_login(staff)
    response = client.post(
        f"/admin/accounts/workspace/{ws.id}/change/",
        {"name": ws.name, "status": new_status, "suspended_reason": "", "billing_email": ""},
    )
    assert response.status_code == 302, response.content[:500]


@pytest.mark.django_db
def test_staff_approval_in_admin_is_logged_as_lakio_team() -> None:
    """Approving a workspace in Django Admin shows in its audit trail, by "Lakio team"."""
    owner = _make_verified_user("owner.review@fintech.et")
    ws = Workspace.objects.create(name="Review Org", status=Workspace.Status.PENDING_REVIEW)
    WorkspaceMembership.objects.create(
        workspace=ws, user=owner, role=WorkspaceMembership.Role.OWNER
    )

    _staff_approve_in_admin(ws, Workspace.Status.ACTIVE, "reviewer@lakio.et")

    event = AuditEvent.objects.for_workspace(ws.id).get(action="workspace.review_approved")
    # Lakio keeps which staff account did it; customers never see it.
    assert event.actor is not None and event.actor.email == "reviewer@lakio.et"
    assert event.actor_email == ""
    assert event.metadata == {
        "from_status": "PENDING_REVIEW",
        "to_status": "ACTIVE",
        "by": "lakio_team",
    }

    client = APIClient()
    client.force_authenticate(user=owner)
    row = client.get(f"/api/workspaces/{ws.id}/audit-events").json()["results"][0]
    assert row["action"] == "workspace.review_approved"
    assert row["actor_id"] is None
    assert row["actor_email"] is None
    assert "reviewer@lakio.et" not in str(row)


@pytest.mark.django_db
def test_staff_rejection_is_logged_and_other_admin_edits_are_not() -> None:
    """Sending a review back to Sandbox is logged; status changes that are not decisions are not."""
    ws = Workspace.objects.create(name="Reject Org", status=Workspace.Status.PENDING_REVIEW)
    _staff_approve_in_admin(ws, Workspace.Status.SANDBOX, "reviewer.reject@lakio.et")
    assert list(AuditEvent.objects.for_workspace(ws.id).values_list("action", flat=True)) == [
        "workspace.review_rejected"
    ]

    other = Workspace.objects.create(name="Other Org", status=Workspace.Status.SANDBOX)
    _staff_approve_in_admin(other, Workspace.Status.PENDING_REVIEW, "reviewer.other@lakio.et")
    assert not AuditEvent.objects.for_workspace(other.id).exists()
