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
