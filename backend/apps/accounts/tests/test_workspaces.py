from __future__ import annotations

import secrets
import uuid
from datetime import datetime, timedelta
from typing import Any

import pytest
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.models import (
    ApiKey,
    AuditEvent,
    User,
    Workspace,
    WorkspaceInvitation,
    WorkspaceMembership,
)
from core.crypto import get_current_pepper, hmac_sha256_hex


def _csrf_client() -> APIClient:
    return APIClient(enforce_csrf_checks=True)


def _request_with_csrf(
    client: APIClient,
    method: str,
    path: str,
    data: dict[str, Any] | None = None,
) -> Any:
    if "csrftoken" not in client.cookies:
        resp = client.get("/api/auth/csrf")
        assert resp.status_code == 200
    csrf_token = client.cookies["csrftoken"].value
    fn = getattr(client, method.lower())
    kwargs: dict[str, Any] = {"headers": {"X-CSRFToken": csrf_token}}
    if data is not None:
        kwargs["data"] = data
        kwargs["format"] = "json"
    return fn(path, **kwargs)


def _make_verified_user(email: str, password: str = "StrongPassword123!") -> User:
    user = User.objects.create_user(email=email, password=password)
    user.email_verified_at = timezone.now()
    user.save(update_fields=["email_verified_at", "updated_at"])
    return user


def _login_client(email: str, password: str = "StrongPassword123!") -> APIClient:
    client = _csrf_client()
    resp = _request_with_csrf(
        client,
        "post",
        "/api/auth/login",
        {"email": email, "password": password},
    )
    assert resp.status_code == 200
    return client


def _create_api_key(*, workspace: Workspace, created_by: User, name: str = "Key") -> ApiKey:
    raw_secret = f"lk_live_{secrets.token_hex(16)}"
    version, pepper = get_current_pepper()
    key = ApiKey.objects.create(
        workspace=workspace,
        name=name,
        environment=ApiKey.Environment.LIVE,
        pepper_version=version,
        prefix=raw_secret[:16],
        key_hash=hmac_sha256_hex(raw_secret, pepper),
        scopes=[ApiKey.Scope.SENDING_ACCESS],
        created_by=created_by,
    )
    assert isinstance(key, ApiKey)
    return key


@pytest.mark.django_db
def test_create_and_list_workspaces_sets_sandbox_owner_and_audit() -> None:
    """Creating a workspace sets SANDBOX, adds OWNER membership, and logs AuditEvent."""
    owner = _make_verified_user("owner@fintech.et")
    client = _login_client("owner@fintech.et")

    resp = _request_with_csrf(
        client,
        "post",
        "/api/workspaces",
        {"name": "  AddisPay OTP  ", "billing_email": "Finance@Fintech.ET"},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "AddisPay OTP"
    assert data["status"] == Workspace.Status.SANDBOX
    assert data["billing_email"] == "finance@fintech.et"
    assert data["role"] == WorkspaceMembership.Role.OWNER
    assert data["member_count"] == 1
    assert data["api_key_count"] == 0

    ws_id = uuid.UUID(data["id"])
    assert WorkspaceMembership.objects.filter(
        workspace_id=ws_id,
        user=owner,
        role=WorkspaceMembership.Role.OWNER,
    ).exists()
    assert AuditEvent.objects.for_workspace(ws_id).filter(action="workspace.created").exists()

    list_resp = client.get("/api/workspaces")
    assert list_resp.status_code == 200
    assert len(list_resp.json()) == 1
    assert list_resp.json()[0]["id"] == data["id"]


@pytest.mark.django_db
def test_create_workspace_blocked_when_user_has_suspended_workspace() -> None:
    """Users with a SUSPENDED workspace cannot create a new workspace; ARCHIVED is allowed."""
    user = _make_verified_user("evader@fintech.et")
    suspended_ws = Workspace.objects.create(
        name="Suspended Org",
        status=Workspace.Status.SUSPENDED,
        suspended_reason=Workspace.SuspendedReason.EMAIL_REPUTATION,
    )
    WorkspaceMembership.objects.create(
        workspace=suspended_ws,
        user=user,
        role=WorkspaceMembership.Role.DEVELOPER,
    )
    client = _login_client("evader@fintech.et")

    blocked = _request_with_csrf(client, "post", "/api/workspaces", {"name": "Fresh Bypass"})
    assert blocked.status_code == 403
    assert blocked.json()["code"] == "SUSPENDED_WORKSPACE_EXISTS"

    suspended_ws.status = Workspace.Status.ARCHIVED
    suspended_ws.save(update_fields=["status", "updated_at"])

    allowed = _request_with_csrf(client, "post", "/api/workspaces", {"name": "Legit Next Org"})
    assert allowed.status_code == 201


@pytest.mark.django_db
def test_cross_tenant_isolation_returns_404_not_403() -> None:
    """Foreign workspace and foreign child resource IDs return canonical 404 NOT_FOUND."""
    user_a = _make_verified_user("user.a@fintech.et")
    user_b = _make_verified_user("user.b@fintech.et")
    member_b = _make_verified_user("member.b@fintech.et")

    ws_a = Workspace.objects.create(name="Workspace A")
    WorkspaceMembership.objects.create(
        workspace=ws_a, user=user_a, role=WorkspaceMembership.Role.OWNER
    )

    ws_b = Workspace.objects.create(name="Workspace B")
    WorkspaceMembership.objects.create(
        workspace=ws_b, user=user_b, role=WorkspaceMembership.Role.OWNER
    )
    b_membership = WorkspaceMembership.objects.create(
        workspace=ws_b,
        user=member_b,
        role=WorkspaceMembership.Role.DEVELOPER,
    )
    b_invite = WorkspaceInvitation.objects.create(
        workspace=ws_b,
        email="other@fintech.et",
        role=WorkspaceInvitation.Role.VIEWER,
        token_hash="a" * 64,
        invited_by=user_b,
        expires_at=timezone.now() + timedelta(days=7),
    )

    client_a = _login_client("user.a@fintech.et")

    for method, path in (
        ("get", f"/api/workspaces/{ws_b.id}"),
        ("patch", f"/api/workspaces/{ws_b.id}"),
        ("post", f"/api/workspaces/{ws_b.id}/submit-review"),
        ("post", f"/api/workspaces/{ws_b.id}/archive"),
        ("post", f"/api/workspaces/{ws_b.id}/transfer-ownership"),
        ("get", f"/api/workspaces/{ws_b.id}/members"),
        ("patch", f"/api/workspaces/{ws_b.id}/members/{b_membership.id}"),
        ("delete", f"/api/workspaces/{ws_b.id}/members/{b_membership.id}"),
        ("get", f"/api/workspaces/{ws_b.id}/members/{b_membership.id}/created-keys"),
        ("get", f"/api/workspaces/{ws_b.id}/invitations"),
        ("delete", f"/api/workspaces/{ws_b.id}/invitations/{b_invite.id}"),
        ("get", f"/api/workspaces/{ws_b.id}/audit-events"),
    ):
        resp = _request_with_csrf(client_a, method, path, {})
        assert resp.status_code == 404, f"Expected 404 for {method} {path}, got {resp.status_code}"
        body = resp.json()
        assert body["code"] == "NOT_FOUND"
        assert "request_id" in body

    # Passing Workspace B's member_id or invitation_id under Workspace A must also 404.
    foreign_transfer = _request_with_csrf(
        client_a,
        "post",
        f"/api/workspaces/{ws_a.id}/transfer-ownership",
        {"target_member_id": str(b_membership.id)},
    )
    assert foreign_transfer.status_code == 404
    assert foreign_transfer.json()["code"] == "NOT_FOUND"

    foreign_role = _request_with_csrf(
        client_a,
        "patch",
        f"/api/workspaces/{ws_a.id}/members/{b_membership.id}",
        {"role": "ADMIN"},
    )
    assert foreign_role.status_code == 404

    foreign_invite = _request_with_csrf(
        client_a,
        "delete",
        f"/api/workspaces/{ws_a.id}/invitations/{b_invite.id}",
    )
    assert foreign_invite.status_code == 404


@pytest.mark.django_db
def test_workspace_role_matrix_settings_and_submit_review() -> None:
    """Enforce OWNER/ADMIN vs DEVELOPER/ACCOUNTANT/VIEWER RBAC permissions."""
    owner = _make_verified_user("owner.rbac@fintech.et")
    admin = _make_verified_user("admin.rbac@fintech.et")
    dev = _make_verified_user("dev.rbac@fintech.et")
    accountant = _make_verified_user("acct.rbac@fintech.et")
    viewer = _make_verified_user("viewer.rbac@fintech.et")

    ws = Workspace.objects.create(name="RBAC Org")
    WorkspaceMembership.objects.create(
        workspace=ws, user=owner, role=WorkspaceMembership.Role.OWNER
    )
    admin_m = WorkspaceMembership.objects.create(
        workspace=ws,
        user=admin,
        role=WorkspaceMembership.Role.ADMIN,
    )
    WorkspaceMembership.objects.create(
        workspace=ws, user=dev, role=WorkspaceMembership.Role.DEVELOPER
    )
    WorkspaceMembership.objects.create(
        workspace=ws,
        user=accountant,
        role=WorkspaceMembership.Role.ACCOUNTANT,
    )
    WorkspaceMembership.objects.create(
        workspace=ws, user=viewer, role=WorkspaceMembership.Role.VIEWER
    )

    for low_email in ("dev.rbac@fintech.et", "acct.rbac@fintech.et", "viewer.rbac@fintech.et"):
        c = _login_client(low_email)
        assert c.get(f"/api/workspaces/{ws.id}").status_code == 200
        assert (
            _request_with_csrf(c, "patch", f"/api/workspaces/{ws.id}", {"name": "Hack"}).status_code
            == 403
        )
        assert (
            _request_with_csrf(c, "post", f"/api/workspaces/{ws.id}/submit-review").status_code
            == 403
        )
        assert c.get(f"/api/workspaces/{ws.id}/members").status_code == 403

    admin_client = _login_client("admin.rbac@fintech.et")
    patch_resp = _request_with_csrf(
        admin_client,
        "patch",
        f"/api/workspaces/{ws.id}",
        {"name": "RBAC Updated", "billing_email": "Billing@Fintech.ET"},
    )
    assert patch_resp.status_code == 200
    assert patch_resp.json()["name"] == "RBAC Updated"
    assert patch_resp.json()["billing_email"] == "billing@fintech.et"

    clear_billing = _request_with_csrf(
        admin_client,
        "patch",
        f"/api/workspaces/{ws.id}",
        {"billing_email": None},
    )
    assert clear_billing.status_code == 200
    assert clear_billing.json()["billing_email"] is None

    # ADMIN cannot archive or transfer ownership (OWNER only).
    assert (
        _request_with_csrf(admin_client, "post", f"/api/workspaces/{ws.id}/archive").status_code
        == 403
    )
    assert (
        _request_with_csrf(
            admin_client,
            "post",
            f"/api/workspaces/{ws.id}/transfer-ownership",
            {"target_member_id": str(admin_m.id)},
        ).status_code
        == 403
    )

    # ADMIN submits SANDBOX -> PENDING_REVIEW; second submit conflicts cleanly.
    review_resp = _request_with_csrf(admin_client, "post", f"/api/workspaces/{ws.id}/submit-review")
    assert review_resp.status_code == 200
    assert review_resp.json()["status"] == Workspace.Status.PENDING_REVIEW

    second_review = _request_with_csrf(
        admin_client, "post", f"/api/workspaces/{ws.id}/submit-review"
    )
    assert second_review.status_code == 409
    assert second_review.json()["code"] == "INVALID_WORKSPACE_STATE"


@pytest.mark.django_db
def test_suspended_vs_archived_member_removal_and_created_keys() -> None:
    """SUSPENDED allows member removal + key revocation; ARCHIVED blocks all writes."""
    owner = _make_verified_user("owner.susp@fintech.et")
    dev = _make_verified_user("dev.susp@fintech.et")

    ws_a = Workspace.objects.create(
        name="Suspended Org",
        status=Workspace.Status.SUSPENDED,
        suspended_reason=Workspace.SuspendedReason.PAYMENT_FAILED,
    )
    WorkspaceMembership.objects.create(
        workspace=ws_a, user=owner, role=WorkspaceMembership.Role.OWNER
    )
    dev_m = WorkspaceMembership.objects.create(
        workspace=ws_a,
        user=dev,
        role=WorkspaceMembership.Role.DEVELOPER,
    )
    dev_key = _create_api_key(workspace=ws_a, created_by=dev, name="Dev Production Key")
    owner_key = _create_api_key(workspace=ws_a, created_by=owner, name="Owner Key")

    ws_b = Workspace.objects.create(name="Foreign Org")
    foreign_key = _create_api_key(workspace=ws_b, created_by=dev, name="Foreign Key")

    owner_client = _login_client("owner.susp@fintech.et")

    # Reads work on SUSPENDED workspace.
    created_keys_resp = owner_client.get(
        f"/api/workspaces/{ws_a.id}/members/{dev_m.id}/created-keys"
    )
    assert created_keys_resp.status_code == 200
    keys_payload = created_keys_resp.json()
    assert len(keys_payload) == 1
    assert keys_payload[0]["id"] == str(dev_key.id)
    assert "key_hash" not in keys_payload[0]

    # Non-allowlisted writes fail with 403 WORKSPACE_DISABLED + suspended_reason.
    blocked_patch = _request_with_csrf(
        owner_client,
        "patch",
        f"/api/workspaces/{ws_a.id}",
        {"name": "Cannot Rename"},
    )
    assert blocked_patch.status_code == 403
    assert blocked_patch.json()["code"] == "WORKSPACE_DISABLED"
    assert blocked_patch.json()["details"]["status"] == "SUSPENDED"
    assert blocked_patch.json()["details"]["suspended_reason"] == "PAYMENT_FAILED"

    blocked_role = _request_with_csrf(
        owner_client,
        "patch",
        f"/api/workspaces/{ws_a.id}/members/{dev_m.id}",
        {"role": "VIEWER"},
    )
    assert blocked_role.status_code == 403
    assert blocked_role.json()["code"] == "WORKSPACE_DISABLED"

    # Cross-tenant key ID passed inside revoke_key_ids must return 404 (not delete dev_m).
    bad_revoke = _request_with_csrf(
        owner_client,
        "delete",
        f"/api/workspaces/{ws_a.id}/members/{dev_m.id}",
        {"revoke_key_ids": [str(foreign_key.id)]},
    )
    assert bad_revoke.status_code == 404
    assert WorkspaceMembership.objects.filter(pk=dev_m.id).exists()

    # Passing owner_key (not created by dev) also returns 404.
    mismatch_revoke = _request_with_csrf(
        owner_client,
        "delete",
        f"/api/workspaces/{ws_a.id}/members/{dev_m.id}",
        {"revoke_key_ids": [str(owner_key.id)]},
    )
    assert mismatch_revoke.status_code == 404

    # Allowlisted member removal succeeds on SUSPENDED workspace and revokes selected key.
    remove_resp = _request_with_csrf(
        owner_client,
        "delete",
        f"/api/workspaces/{ws_a.id}/members/{dev_m.id}",
        {"revoke_key_ids": [str(dev_key.id)]},
    )
    assert remove_resp.status_code == 200
    assert remove_resp.json() == {
        "removed_member_id": str(dev_m.id),
        "revoked_key_ids": [str(dev_key.id)],
    }
    assert not WorkspaceMembership.objects.filter(pk=dev_m.id).exists()
    dev_key.refresh_from_db()
    assert dev_key.revoked_at is not None
    assert dev_key.revoked_by == owner

    # Once ARCHIVED, even member removal is blocked.
    other_dev = _make_verified_user("dev2.susp@fintech.et")
    other_m = WorkspaceMembership.objects.create(
        workspace=ws_a,
        user=other_dev,
        role=WorkspaceMembership.Role.DEVELOPER,
    )
    ws_a.status = Workspace.Status.ARCHIVED
    ws_a.save(update_fields=["status", "updated_at"])

    archived_remove = _request_with_csrf(
        owner_client,
        "delete",
        f"/api/workspaces/{ws_a.id}/members/{other_m.id}",
    )
    assert archived_remove.status_code == 403
    assert archived_remove.json()["code"] == "WORKSPACE_DISABLED"
    assert archived_remove.json()["details"]["status"] == "ARCHIVED"


@pytest.mark.django_db
def test_ownership_transfer_owner_protection_and_archive_cascade() -> None:
    """Transfer swaps single OWNER cleanly; archiving revokes keys and open invites."""
    owner = _make_verified_user("owner.xfer@fintech.et")
    admin = _make_verified_user("admin.xfer@fintech.et")
    viewer = _make_verified_user("viewer.xfer@fintech.et")

    ws = Workspace.objects.create(name="Transfer Org")
    owner_m = WorkspaceMembership.objects.create(
        workspace=ws,
        user=owner,
        role=WorkspaceMembership.Role.OWNER,
    )
    admin_m = WorkspaceMembership.objects.create(
        workspace=ws,
        user=admin,
        role=WorkspaceMembership.Role.ADMIN,
    )
    viewer_m = WorkspaceMembership.objects.create(
        workspace=ws,
        user=viewer,
        role=WorkspaceMembership.Role.VIEWER,
    )

    owner_client = _login_client("owner.xfer@fintech.et")
    admin_client = _login_client("admin.xfer@fintech.et")

    # ADMIN cannot demote or remove OWNER; OWNER cannot remove self.
    assert (
        _request_with_csrf(
            admin_client,
            "patch",
            f"/api/workspaces/{ws.id}/members/{owner_m.id}",
            {"role": "VIEWER"},
        ).status_code
        == 409
    )
    assert (
        _request_with_csrf(
            admin_client,
            "delete",
            f"/api/workspaces/{ws.id}/members/{owner_m.id}",
        ).status_code
        == 409
    )
    assert (
        _request_with_csrf(
            admin_client,
            "delete",
            f"/api/workspaces/{ws.id}/members/{admin_m.id}",
        ).status_code
        == 403
    )

    # Update viewer -> DEVELOPER.
    role_resp = _request_with_csrf(
        admin_client,
        "patch",
        f"/api/workspaces/{ws.id}/members/{viewer_m.id}",
        {"role": "DEVELOPER"},
    )
    assert role_resp.status_code == 200
    assert role_resp.json()["role"] == "DEVELOPER"

    # Transfer ownership OWNER -> ADMIN.
    xfer_resp = _request_with_csrf(
        owner_client,
        "post",
        f"/api/workspaces/{ws.id}/transfer-ownership",
        {"target_member_id": str(admin_m.id)},
    )
    assert xfer_resp.status_code == 200
    assert xfer_resp.json() == {
        "workspace_id": str(ws.id),
        "new_owner_member_id": str(admin_m.id),
        "previous_owner_role": WorkspaceMembership.Role.ADMIN,
    }
    owner_m.refresh_from_db()
    admin_m.refresh_from_db()
    assert owner_m.role == WorkspaceMembership.Role.ADMIN
    assert admin_m.role == WorkspaceMembership.Role.OWNER

    # Create active keys & open invitation, then have the new OWNER archive the workspace.
    active_key = _create_api_key(workspace=ws, created_by=admin, name="Active Key")
    open_invite = WorkspaceInvitation.objects.create(
        workspace=ws,
        email="pending@fintech.et",
        role=WorkspaceInvitation.Role.VIEWER,
        token_hash="b" * 64,
        invited_by=admin,
        expires_at=timezone.now() + timedelta(days=7),
    )

    archive_resp = _request_with_csrf(admin_client, "post", f"/api/workspaces/{ws.id}/archive")
    assert archive_resp.status_code == 200
    assert archive_resp.json() == {
        "id": str(ws.id),
        "status": Workspace.Status.ARCHIVED,
        "revoked_api_keys_count": 1,
        "revoked_invitations_count": 1,
    }
    ws.refresh_from_db()
    active_key.refresh_from_db()
    open_invite.refresh_from_db()
    assert ws.status == Workspace.Status.ARCHIVED
    assert active_key.revoked_at is not None
    assert active_key.revoked_by == admin
    assert open_invite.revoked_at is not None

    # Writing to ARCHIVED workspace fails with 403 WORKSPACE_DISABLED.
    assert (
        _request_with_csrf(
            admin_client,
            "post",
            f"/api/workspaces/{ws.id}/archive",
        ).status_code
        == 403
    )


@pytest.mark.django_db
def test_member_list_shows_when_each_member_last_signed_in() -> None:
    """Signing in records the time; a member who never signed in has no time."""
    owner = _make_verified_user("owner.login@fintech.et")
    newcomer = _make_verified_user("new.login@fintech.et")
    ws = Workspace.objects.create(name="Login Org")
    WorkspaceMembership.objects.create(
        workspace=ws, user=owner, role=WorkspaceMembership.Role.OWNER
    )
    WorkspaceMembership.objects.create(
        workspace=ws, user=newcomer, role=WorkspaceMembership.Role.DEVELOPER
    )
    before = timezone.now()

    client = _login_client("owner.login@fintech.et")
    response = client.get(f"/api/workspaces/{ws.id}/members")

    assert response.status_code == 200
    by_email = {row["email"]: row for row in response.json()}
    owner_login = by_email["owner.login@fintech.et"]["last_login_at"]
    assert owner_login is not None
    assert datetime.fromisoformat(owner_login) >= before
    assert by_email["new.login@fintech.et"]["last_login_at"] is None
