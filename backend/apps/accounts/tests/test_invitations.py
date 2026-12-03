from __future__ import annotations

import re
from datetime import timedelta
from typing import Any
from urllib.parse import parse_qs, urlparse

import pytest
from django.core import mail
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.models import (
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


def _extract_invite_token(email_body: Any) -> str:
    match = re.search(r"https?://\S+", str(email_body))
    assert match is not None
    query = parse_qs(urlparse(match.group(0)).query)
    return query["token"][0]


@pytest.mark.django_db
def test_create_accept_invitation_happy_path_and_hashed_token(
    django_capture_on_commit_callbacks: Any,
) -> None:
    """Invites store only HMAC-SHA256 token_hash, block duplicate open invites, and accept once."""
    owner = _make_verified_user("owner.inv@fintech.et")
    ws = Workspace.objects.create(name="AddisPay OTP")
    WorkspaceMembership.objects.create(
        workspace=ws, user=owner, role=WorkspaceMembership.Role.OWNER
    )

    owner_client = _login_client("owner.inv@fintech.et")
    mail.outbox.clear()

    with django_capture_on_commit_callbacks(execute=True):
        create_resp = _request_with_csrf(
            owner_client,
            "post",
            f"/api/workspaces/{ws.id}/invitations",
            {"email": "  Selam@Fintech.ET ", "role": WorkspaceInvitation.Role.ACCOUNTANT},
        )
    assert create_resp.status_code == 201
    invite_data = create_resp.json()
    assert invite_data["email"] == "selam@fintech.et"
    assert invite_data["role"] == "ACCOUNTANT"
    assert "token_hash" not in invite_data
    assert "token" not in invite_data
    assert len(mail.outbox) == 1

    raw_token = _extract_invite_token(mail.outbox[0].body)
    _, pepper = get_current_pepper()
    stored_invite = WorkspaceInvitation.objects.for_workspace(ws.id).get(id=invite_data["id"])
    assert stored_invite.token_hash == hmac_sha256_hex(raw_token, pepper)
    assert stored_invite.token_hash != raw_token

    # Duplicate open invite for case-variant email returns 409 INVITATION_ALREADY_OPEN.
    dup_resp = _request_with_csrf(
        owner_client,
        "post",
        f"/api/workspaces/{ws.id}/invitations",
        {"email": "SELAM@FINTECH.ET", "role": WorkspaceInvitation.Role.VIEWER},
    )
    assert dup_resp.status_code == 409
    assert dup_resp.json()["code"] == "INVITATION_ALREADY_OPEN"

    # Invitee verifies & logs in, then accepts invitation.
    selam = _make_verified_user("selam@fintech.et")
    selam_client = _login_client("selam@fintech.et")
    accept_resp = _request_with_csrf(
        selam_client,
        "post",
        "/api/invitations/accept",
        {"token": raw_token},
    )
    assert accept_resp.status_code == 200
    assert accept_resp.json()["workspace_id"] == str(ws.id)
    assert accept_resp.json()["role"] == "ACCOUNTANT"
    assert (
        WorkspaceMembership.objects.for_workspace(ws.id)
        .filter(
            user=selam,
            role=WorkspaceMembership.Role.ACCOUNTANT,
        )
        .exists()
    )

    # Replaying accepted token returns 400 INVALID_INVITATION_TOKEN.
    replay_resp = _request_with_csrf(
        selam_client,
        "post",
        "/api/invitations/accept",
        {"token": raw_token},
    )
    assert replay_resp.status_code == 400
    assert replay_resp.json()["code"] == "INVALID_INVITATION_TOKEN"

    # Inviting someone who is already a member returns 409 ALREADY_WORKSPACE_MEMBER.
    already_resp = _request_with_csrf(
        owner_client,
        "post",
        f"/api/workspaces/{ws.id}/invitations",
        {"email": "selam@fintech.et", "role": WorkspaceInvitation.Role.ADMIN},
    )
    assert already_resp.status_code == 409
    assert already_resp.json()["code"] == "ALREADY_WORKSPACE_MEMBER"

    assert AuditEvent.objects.for_workspace(ws.id).filter(action="invitation.accepted").exists()


@pytest.mark.django_db
def test_invitation_email_mismatch_expiry_autorevoke_and_disabled_workspace(
    django_capture_on_commit_callbacks: Any,
) -> None:
    """Wrong email gets 403 mismatch; expired open invite auto-revokes on re-invite."""
    owner = _make_verified_user("owner.exp@fintech.et")
    attacker = _make_verified_user("attacker@fintech.et")
    ws = Workspace.objects.create(name="Expire Org")
    WorkspaceMembership.objects.create(
        workspace=ws, user=owner, role=WorkspaceMembership.Role.OWNER
    )

    owner_client = _login_client("owner.exp@fintech.et")
    mail.outbox.clear()

    with django_capture_on_commit_callbacks(execute=True):
        first_resp = _request_with_csrf(
            owner_client,
            "post",
            f"/api/workspaces/{ws.id}/invitations",
            {"email": "victim@fintech.et", "role": WorkspaceInvitation.Role.DEVELOPER},
        )
    assert first_resp.status_code == 201
    first_token = _extract_invite_token(mail.outbox[0].body)

    # Wrong authenticated user cannot hijack another email's invite link.
    attacker_client = _login_client("attacker@fintech.et")
    mismatch_resp = _request_with_csrf(
        attacker_client,
        "post",
        "/api/invitations/accept",
        {"token": first_token},
    )
    assert mismatch_resp.status_code == 403
    assert mismatch_resp.json()["code"] == "INVITATION_EMAIL_MISMATCH"
    assert not WorkspaceMembership.objects.for_workspace(ws.id).filter(user=attacker).exists()

    # Force expiry on first invite, confirm accept fails and re-invite auto-revokes it cleanly.
    first_invite = WorkspaceInvitation.objects.for_workspace(ws.id).get(id=first_resp.json()["id"])
    first_invite.expires_at = timezone.now() - timedelta(minutes=5)
    first_invite.save(update_fields=["expires_at"])

    with django_capture_on_commit_callbacks(execute=True):
        reinvite_resp = _request_with_csrf(
            owner_client,
            "post",
            f"/api/workspaces/{ws.id}/invitations",
            {"email": "victim@fintech.et", "role": WorkspaceInvitation.Role.ADMIN},
        )
    assert reinvite_resp.status_code == 201
    first_invite.refresh_from_db()
    assert first_invite.revoked_at is not None

    # Expired token fails cleanly.
    victim = _make_verified_user("victim@fintech.et")
    victim_client = _login_client("victim@fintech.et")
    expired_accept = _request_with_csrf(
        victim_client,
        "post",
        "/api/invitations/accept",
        {"token": first_token},
    )
    assert expired_accept.status_code == 400
    assert expired_accept.json()["code"] == "INVALID_INVITATION_TOKEN"

    # Accepting into a SUSPENDED workspace fails with 403 WORKSPACE_DISABLED.
    second_token = _extract_invite_token(mail.outbox[1].body)
    ws.status = Workspace.Status.SUSPENDED
    ws.suspended_reason = Workspace.SuspendedReason.MANUAL
    ws.save(update_fields=["status", "suspended_reason", "updated_at"])

    disabled_accept = _request_with_csrf(
        victim_client,
        "post",
        "/api/invitations/accept",
        {"token": second_token},
    )
    assert disabled_accept.status_code == 403
    assert disabled_accept.json()["code"] == "WORKSPACE_DISABLED"
    assert not WorkspaceMembership.objects.for_workspace(ws.id).filter(user=victim).exists()


@pytest.mark.django_db
def test_list_revoke_invitation_rbac_and_cross_tenant_404(
    django_capture_on_commit_callbacks: Any,
) -> None:
    """OWNER/ADMIN can list & revoke invites; non-admins get 403; foreign IDs return 404."""
    owner = _make_verified_user("owner.rev@fintech.et")
    dev = _make_verified_user("dev.rev@fintech.et")
    ws_a = Workspace.objects.create(name="Org A")
    ws_b = Workspace.objects.create(name="Org B")
    WorkspaceMembership.objects.create(
        workspace=ws_a, user=owner, role=WorkspaceMembership.Role.OWNER
    )
    WorkspaceMembership.objects.create(
        workspace=ws_a, user=dev, role=WorkspaceMembership.Role.DEVELOPER
    )
    WorkspaceMembership.objects.create(
        workspace=ws_b, user=dev, role=WorkspaceMembership.Role.OWNER
    )

    b_invite = WorkspaceInvitation.objects.create(
        workspace=ws_b,
        email="b.guest@fintech.et",
        role=WorkspaceInvitation.Role.VIEWER,
        token_hash="c" * 64,
        invited_by=dev,
        expires_at=timezone.now() + timedelta(days=7),
    )

    owner_client = _login_client("owner.rev@fintech.et")
    dev_client = _login_client("dev.rev@fintech.et")

    mail.outbox.clear()
    with django_capture_on_commit_callbacks(execute=True):
        inv_resp = _request_with_csrf(
            owner_client,
            "post",
            f"/api/workspaces/{ws_a.id}/invitations",
            {"email": "guest.a@fintech.et", "role": WorkspaceInvitation.Role.VIEWER},
        )
    assert inv_resp.status_code == 201
    inv_id = inv_resp.json()["id"]
    raw_token = _extract_invite_token(mail.outbox[0].body)

    # DEVELOPER cannot list or revoke A's invitations (403).
    assert dev_client.get(f"/api/workspaces/{ws_a.id}/invitations").status_code == 403
    assert (
        _request_with_csrf(
            dev_client,
            "delete",
            f"/api/workspaces/{ws_a.id}/invitations/{inv_id}",
        ).status_code
        == 403
    )

    # OWNER of A cannot revoke B's invitation under A (404).
    assert (
        _request_with_csrf(
            owner_client,
            "delete",
            f"/api/workspaces/{ws_a.id}/invitations/{b_invite.id}",
        ).status_code
        == 404
    )

    # OWNER lists and revokes A's invitation.
    list_resp = owner_client.get(f"/api/workspaces/{ws_a.id}/invitations")
    assert list_resp.status_code == 200
    assert len(list_resp.json()) == 1

    revoke_resp = _request_with_csrf(
        owner_client,
        "delete",
        f"/api/workspaces/{ws_a.id}/invitations/{inv_id}",
    )
    assert revoke_resp.status_code == 200
    assert revoke_resp.json()["revoked_at"] is not None

    # Revoked token can no longer be accepted.
    _make_verified_user("guest.a@fintech.et")
    guest_client = _login_client("guest.a@fintech.et")
    assert (
        _request_with_csrf(
            guest_client,
            "post",
            "/api/invitations/accept",
            {"token": raw_token},
        ).status_code
        == 400
    )
