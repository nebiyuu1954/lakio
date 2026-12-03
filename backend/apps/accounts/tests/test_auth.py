from __future__ import annotations

import re
from datetime import timedelta
from typing import Any
from urllib.parse import parse_qs, urlparse

import pytest
from django.core import mail
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.features.auth.services import build_verification_token
from apps.accounts.models import AuditEvent, User, Workspace, WorkspaceMembership


def _csrf_client() -> APIClient:
    return APIClient(enforce_csrf_checks=True)


def _post_with_csrf(
    client: APIClient,
    path: str,
    data: dict[str, Any] | None = None,
    *,
    remote_addr: str = "127.0.0.1",
) -> Any:
    if "csrftoken" not in client.cookies:
        csrf_resp = client.get("/api/auth/csrf", REMOTE_ADDR=remote_addr)
        assert csrf_resp.status_code == 200
    csrf_token = client.cookies["csrftoken"].value
    return client.post(
        path,
        data=data or {},
        format="json",
        headers={"X-CSRFToken": csrf_token},
        REMOTE_ADDR=remote_addr,
    )


def _extract_query_params(email_body: str) -> dict[str, list[str]]:
    match = re.search(r"https?://\S+", email_body)
    assert match is not None
    return parse_qs(urlparse(match.group(0)).query)


@pytest.mark.django_db
def test_csrf_bootstrap_and_csrf_failure_json_envelope() -> None:
    """GET /api/auth/csrf issues cookie and missing X-CSRFToken fails with JSON 403."""
    client = _csrf_client()
    resp = client.get("/api/auth/csrf")
    assert resp.status_code == 200
    assert "csrf_token" in resp.json()
    assert resp.cookies["csrftoken"]["httponly"] is not True
    assert resp.cookies["csrftoken"]["samesite"] == "Lax"

    for path in (
        "/api/auth/register",
        "/api/auth/verify-email",
        "/api/auth/verify-email/resend",
        "/api/auth/login",
        "/api/auth/password-reset",
        "/api/auth/password-reset/confirm",
    ):
        fail_resp = client.post(path, data={}, format="json")
        assert fail_resp.status_code == 403
        payload = fail_resp.json()
        assert payload["code"] == "CSRF_FAILED"
        assert "request_id" in payload
        assert fail_resp.headers["X-Request-ID"] == payload["request_id"]


@pytest.mark.django_db
def test_register_normalizes_email_stamps_terms_and_blocks_duplicates() -> None:
    """Register normalizes email, stamps terms, sends mail, and blocks duplicates with 400."""
    client = _csrf_client()
    resp = _post_with_csrf(
        client,
        "/api/auth/register",
        {"email": "  Abebe.K@Fintech.ET ", "password": "StrongPassword123!"},
    )
    assert resp.status_code == 201
    assert "sessionid" not in resp.cookies
    body = resp.json()
    assert body["user"]["email"] == "abebe.k@fintech.et"
    assert body["user"]["email_verified_at"] is None
    assert body["user"]["terms_accepted_at"] is not None
    assert body["user"]["terms_version"] == "2026-11"
    assert len(mail.outbox) == 1
    assert mail.outbox[0].to == ["abebe.k@fintech.et"]

    weak_resp = _post_with_csrf(
        client,
        "/api/auth/register",
        {"email": "weak@fintech.et", "password": "123"},
    )
    assert weak_resp.status_code == 400
    assert weak_resp.json()["code"] == "VALIDATION_ERROR"
    assert "password" in weak_resp.json()["details"]

    dup_resp = _post_with_csrf(
        client,
        "/api/auth/register",
        {"email": "ABEBE.K@fintech.et", "password": "StrongPassword123!"},
    )
    assert dup_resp.status_code == 400
    assert dup_resp.json()["code"] == "VALIDATION_ERROR"
    assert dup_resp.json()["details"] == {
        "email": ["A user with this email already exists."],
    }


@pytest.mark.django_db
def test_verify_first_login_gate_and_single_use_verification() -> None:
    """Unverified users cannot log in; verification is single-use and rejects bad tokens."""
    client = _csrf_client()
    _post_with_csrf(
        client,
        "/api/auth/register",
        {"email": "selam@fintech.et", "password": "StrongPassword123!"},
    )
    params = _extract_query_params(str(mail.outbox[0].body))
    token = params["token"][0]

    # Wrong password on unverified user must still return 401 (no pre-auth enumeration).
    bad_pw_resp = _post_with_csrf(
        client,
        "/api/auth/login",
        {"email": "selam@fintech.et", "password": "WrongPassword999!"},
    )
    assert bad_pw_resp.status_code == 401
    assert bad_pw_resp.json()["code"] == "INVALID_CREDENTIALS"

    # Valid password before email verification returns 403 EMAIL_NOT_VERIFIED.
    unverified_resp = _post_with_csrf(
        client,
        "/api/auth/login",
        {"email": "selam@fintech.et", "password": "StrongPassword123!"},
    )
    assert unverified_resp.status_code == 403
    assert unverified_resp.json()["code"] == "EMAIL_NOT_VERIFIED"

    # Tampered token fails.
    bad_token_resp = _post_with_csrf(
        client,
        "/api/auth/verify-email",
        {"token": f"{token}tampered"},
    )
    assert bad_token_resp.status_code == 400
    assert bad_token_resp.json()["code"] == "INVALID_VERIFICATION_TOKEN"

    # Valid token verifies user.
    verify_resp = _post_with_csrf(client, "/api/auth/verify-email", {"token": token})
    assert verify_resp.status_code == 200
    assert verify_resp.json()["email_verified_at"] is not None

    # Replaying the same token fails.
    replay_resp = _post_with_csrf(client, "/api/auth/verify-email", {"token": token})
    assert replay_resp.status_code == 400
    assert replay_resp.json()["code"] == "INVALID_VERIFICATION_TOKEN"

    # Verified user can now sign in.
    login_resp = _post_with_csrf(
        client,
        "/api/auth/login",
        {"email": "SELAM@fintech.et", "password": "StrongPassword123!"},
    )
    assert login_resp.status_code == 200
    assert login_resp.json()["email"] == "selam@fintech.et"
    assert login_resp.cookies["sessionid"]["httponly"] is True
    assert login_resp.cookies["sessionid"]["samesite"] == "Lax"


@pytest.mark.django_db
def test_verify_email_rejects_expired_token(settings: Any) -> None:
    """Verification token older than TTL fails with INVALID_VERIFICATION_TOKEN."""
    user = User.objects.create_user(email="expired@fintech.et", password="StrongPassword123!")
    token = build_verification_token(user)
    settings.EMAIL_VERIFICATION_TOKEN_TTL_SECONDS = timedelta(seconds=-1).total_seconds()

    client = _csrf_client()
    resp = _post_with_csrf(client, "/api/auth/verify-email", {"token": token})
    assert resp.status_code == 400
    assert resp.json()["code"] == "INVALID_VERIFICATION_TOKEN"


@pytest.mark.django_db
def test_resend_verification_is_non_enumerating() -> None:
    """Resend returns identical 200 for unknown, verified, and unverified emails."""
    client = _csrf_client()
    _post_with_csrf(
        client,
        "/api/auth/register",
        {"email": "pending@fintech.et", "password": "StrongPassword123!"},
    )
    User.objects.create_user(
        email="already@fintech.et",
        password="StrongPassword123!",
        email_verified_at=timezone.now(),
    )
    mail.outbox.clear()

    r1 = _post_with_csrf(client, "/api/auth/verify-email/resend", {"email": "nobody@fintech.et"})
    r2 = _post_with_csrf(client, "/api/auth/verify-email/resend", {"email": "already@fintech.et"})
    assert r1.status_code == 200
    assert r2.status_code == 200
    assert r1.json() == r2.json()
    assert len(mail.outbox) == 0

    r3 = _post_with_csrf(client, "/api/auth/verify-email/resend", {"email": "PENDING@fintech.et"})
    assert r3.status_code == 200
    assert len(mail.outbox) == 1


@pytest.mark.django_db
def test_me_logout_and_inactive_user_login_rejection() -> None:
    """Logout invalidates server-side session immediately; inactive users get 401."""
    user = User.objects.create_user(
        email="dawit@fintech.et",
        password="StrongPassword123!",
        email_verified_at=timezone.now(),
    )
    client = _csrf_client()

    unauth_me = client.get("/api/auth/me")
    assert unauth_me.status_code == 403
    assert unauth_me.json()["code"] == "NOT_AUTHENTICATED"

    assert (
        _post_with_csrf(
            client,
            "/api/auth/login",
            {"email": "dawit@fintech.et", "password": "StrongPassword123!"},
        ).status_code
        == 200
    )

    me_resp = client.get("/api/auth/me")
    assert me_resp.status_code == 200
    assert me_resp.json()["email"] == "dawit@fintech.et"

    # Missing CSRF on authenticated logout is blocked.
    assert client.post("/api/auth/logout").status_code == 403

    logout_resp = _post_with_csrf(client, "/api/auth/logout")
    assert logout_resp.status_code == 204
    assert client.get("/api/auth/me").status_code == 403

    # Inactive user cannot sign in and gets identical 401 payload.
    user.is_active = False
    user.save(update_fields=["is_active"])
    inactive_login = _post_with_csrf(
        client,
        "/api/auth/login",
        {"email": "dawit@fintech.et", "password": "StrongPassword123!"},
    )
    assert inactive_login.status_code == 401
    assert inactive_login.json()["code"] == "INVALID_CREDENTIALS"


@pytest.mark.django_db
def test_password_change_keeps_current_session_and_invalidates_others() -> None:
    """Authenticated password change keeps caller logged in while purging other sessions."""
    User.objects.create_user(
        email="multi@fintech.et",
        password="OldPassword123!",
        email_verified_at=timezone.now(),
    )
    client_a = _csrf_client()
    client_b = _csrf_client()

    assert (
        _post_with_csrf(
            client_a,
            "/api/auth/login",
            {"email": "multi@fintech.et", "password": "OldPassword123!"},
        ).status_code
        == 200
    )
    assert (
        _post_with_csrf(
            client_b,
            "/api/auth/login",
            {"email": "multi@fintech.et", "password": "OldPassword123!"},
        ).status_code
        == 200
    )

    wrong_current = _post_with_csrf(
        client_a,
        "/api/auth/password/change",
        {"current_password": "WrongPassword123!", "new_password": "NewPassword456!"},
    )
    assert wrong_current.status_code == 400
    assert "current_password" in wrong_current.json()["details"]

    change_resp = _post_with_csrf(
        client_a,
        "/api/auth/password/change",
        {"current_password": "OldPassword123!", "new_password": "NewPassword456!"},
    )
    assert change_resp.status_code == 200

    # Caller keeps active session via update_session_auth_hash; other device is invalidated.
    assert client_a.get("/api/auth/me").status_code == 200
    assert client_b.get("/api/auth/me").status_code == 403


@pytest.mark.django_db
def test_password_reset_is_non_enumerating_and_purges_all_sessions() -> None:
    """Password reset confirm invalidates all active sessions and prevents token replay."""
    User.objects.create_user(
        email="reset@fintech.et",
        password="InitialPassword123!",
        email_verified_at=timezone.now(),
    )
    session_client = _csrf_client()
    assert (
        _post_with_csrf(
            session_client,
            "/api/auth/login",
            {"email": "reset@fintech.et", "password": "InitialPassword123!"},
        ).status_code
        == 200
    )

    anon_client = _csrf_client()
    unknown_resp = _post_with_csrf(
        anon_client,
        "/api/auth/password-reset",
        {"email": "missing@fintech.et"},
    )
    assert unknown_resp.status_code == 200
    assert len(mail.outbox) == 0

    known_resp = _post_with_csrf(
        anon_client,
        "/api/auth/password-reset",
        {"email": "RESET@fintech.et"},
    )
    assert known_resp.status_code == 200
    assert known_resp.json() == unknown_resp.json()
    assert len(mail.outbox) == 1

    params = _extract_query_params(str(mail.outbox[0].body))
    uid = params["uid"][0]
    token = params["token"][0]

    bad_confirm = _post_with_csrf(
        anon_client,
        "/api/auth/password-reset/confirm",
        {"uid": "not-valid-b64", "token": token, "new_password": "BrandNewPassword789!"},
    )
    assert bad_confirm.status_code == 400
    assert bad_confirm.json()["code"] == "INVALID_RESET_TOKEN"

    confirm_resp = _post_with_csrf(
        anon_client,
        "/api/auth/password-reset/confirm",
        {"uid": uid, "token": token, "new_password": "BrandNewPassword789!"},
    )
    assert confirm_resp.status_code == 200

    # All existing sessions must now be invalid.
    assert session_client.get("/api/auth/me").status_code == 403

    # Token cannot be replayed.
    replay_resp = _post_with_csrf(
        anon_client,
        "/api/auth/password-reset/confirm",
        {"uid": uid, "token": token, "new_password": "AnotherPassword000!"},
    )
    assert replay_resp.status_code == 400
    assert replay_resp.json()["code"] == "INVALID_RESET_TOKEN"

    # New password works.
    login_resp = _post_with_csrf(
        anon_client,
        "/api/auth/login",
        {"email": "reset@fintech.et", "password": "BrandNewPassword789!"},
    )
    assert login_resp.status_code == 200


@pytest.mark.django_db
def test_auth_throttles_per_ip_and_per_normalized_email() -> None:
    """Login throttles 5/min per IP and per email; reset & resend throttle 3/hour."""
    User.objects.create_user(
        email="target@fintech.et",
        password="StrongPassword123!",
        email_verified_at=timezone.now(),
    )

    # 5 failed attempts from 5 distinct IPs hit the per-email 5/min ceiling on the 6th.
    for idx in range(5):
        client = _csrf_client()
        email_variant = "Target@fintech.et" if idx % 2 == 0 else "target@fintech.et"
        resp = _post_with_csrf(
            client,
            "/api/auth/login",
            {"email": email_variant, "password": "x"},
            remote_addr=f"10.0.0.{idx + 1}",
        )
        assert resp.status_code == 401

    throttled_email = _post_with_csrf(
        _csrf_client(),
        "/api/auth/login",
        {"email": "TARGET@fintech.et", "password": "StrongPassword123!"},
        remote_addr="10.0.0.99",
    )
    assert throttled_email.status_code == 429
    assert throttled_email.json()["code"] == "RATE_LIMIT_EXCEEDED"
    assert "retry_after_seconds" in throttled_email.json()["details"]
    assert "Retry-After" in throttled_email.headers

    # Password reset throttle: 3/hour per IP.
    reset_client = _csrf_client()
    for idx in range(3):
        resp = _post_with_csrf(
            reset_client,
            "/api/auth/password-reset",
            {"email": f"user{idx}@fintech.et"},
            remote_addr="10.0.1.1",
        )
        assert resp.status_code == 200

    throttled_reset = _post_with_csrf(
        reset_client,
        "/api/auth/password-reset",
        {"email": "user99@fintech.et"},
        remote_addr="10.0.1.1",
    )
    assert throttled_reset.status_code == 429
    assert throttled_reset.json()["code"] == "RATE_LIMIT_EXCEEDED"


@pytest.mark.django_db
def test_delete_account_me_guard_and_audit_preservation() -> None:
    """DELETE /api/auth/me blocks active OWNERs with 409 and preserves AuditEvent when allowed."""
    owner = User.objects.create_user(
        email="leave@fintech.et",
        password="StrongPassword123!",
        email_verified_at=timezone.now(),
    )
    ws = Workspace.objects.create(name="Archived Later Org")
    WorkspaceMembership.objects.create(
        workspace=ws, user=owner, role=WorkspaceMembership.Role.OWNER
    )
    audit = AuditEvent.objects.create(
        workspace=ws,
        actor=owner,
        action="workspace.created",
        target_type="Workspace",
        target_id=ws.id,
    )

    client = _csrf_client()
    login_resp = _post_with_csrf(
        client,
        "/api/auth/login",
        {"email": "leave@fintech.et", "password": "StrongPassword123!"},
    )
    assert login_resp.status_code == 200
    csrf_token = client.cookies["csrftoken"].value

    # Wrong current_password -> 400 VALIDATION_ERROR.
    bad_pw = client.delete(
        "/api/auth/me",
        data={"current_password": "WrongPassword999!"},
        format="json",
        headers={"X-CSRFToken": csrf_token},
    )
    assert bad_pw.status_code == 400
    assert bad_pw.json()["code"] == "VALIDATION_ERROR"

    # Active non-ARCHIVED OWNER -> 409 OWNER_OF_ACTIVE_WORKSPACES.
    blocked = client.delete(
        "/api/auth/me",
        data={"current_password": "StrongPassword123!"},
        format="json",
        headers={"X-CSRFToken": csrf_token},
    )
    assert blocked.status_code == 409
    assert blocked.json()["code"] == "OWNER_OF_ACTIVE_WORKSPACES"
    assert User.objects.filter(pk=owner.id).exists()

    # Once archived (or ownership transferred), DELETE /api/auth/me succeeds and keeps AuditEvent.
    ws.status = Workspace.Status.ARCHIVED
    ws.save(update_fields=["status", "updated_at"])

    deleted = client.delete(
        "/api/auth/me",
        data={"current_password": "StrongPassword123!"},
        format="json",
        headers={"X-CSRFToken": csrf_token},
    )
    assert deleted.status_code == 204
    assert not User.objects.filter(pk=owner.id).exists()
    assert client.get("/api/auth/me").status_code in (401, 403)
    audit.refresh_from_db()
    assert audit.actor is None
