from __future__ import annotations

import secrets
import uuid
from datetime import datetime, timedelta
from typing import Any

import pytest
from django.utils import timezone
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.request import Request
from rest_framework.test import APIClient, APIRequestFactory

from apps.accounts.features.api_keys.authentication import ApiKeyAuthentication
from apps.accounts.models import ApiKey, AuditEvent, User, Workspace, WorkspaceMembership
from core.crypto import get_current_pepper, hmac_sha256_hex

PASSWORD = "StrongPassword123!"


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


def _make_verified_user(email: str) -> User:
    user = User.objects.create_user(email=email, password=PASSWORD)
    user.email_verified_at = timezone.now()
    user.save(update_fields=["email_verified_at", "updated_at"])
    return user


def _login_client(email: str) -> APIClient:
    client = _csrf_client()
    resp = _request_with_csrf(
        client,
        "post",
        "/api/auth/login",
        {"email": email, "password": PASSWORD},
    )
    assert resp.status_code == 200
    return client


def _add_member(*, workspace: Workspace, email: str, role: str) -> WorkspaceMembership:
    user = _make_verified_user(email)
    membership = WorkspaceMembership.objects.create(
        workspace=workspace,
        user=user,
        role=role,
    )
    assert isinstance(membership, WorkspaceMembership)
    return membership


def _create_raw_key(environment: str = ApiKey.Environment.LIVE) -> str:
    prefix = "lk_test_" if environment == ApiKey.Environment.TEST else "lk_live_"
    return f"{prefix}{secrets.token_hex(16)}"


def _store_key(
    *,
    workspace: Workspace,
    created_by: User,
    raw_key: str,
    scopes: list[str],
    environment: str = ApiKey.Environment.LIVE,
    expires_at: datetime | None = None,
    pepper_version: int | None = None,
    pepper: bytes | None = None,
) -> ApiKey:
    if pepper_version is None or pepper is None:
        pepper_version, pepper = get_current_pepper()
    api_key = ApiKey.objects.create(
        workspace=workspace,
        name="Stored Key",
        environment=environment,
        pepper_version=pepper_version,
        prefix=raw_key[:16],
        key_hash=hmac_sha256_hex(raw_key, pepper),
        scopes=scopes,
        created_by=created_by,
        expires_at=expires_at,
    )
    assert isinstance(api_key, ApiKey)
    return api_key


@pytest.mark.django_db
def test_create_reveals_secret_once_and_list_never_exposes_hash() -> None:
    """Creation returns the raw secret once; listing returns metadata only."""
    owner = _make_verified_user("owner.keys@fintech.et")
    ws = Workspace.objects.create(name="Keys Org", status=Workspace.Status.ACTIVE)
    WorkspaceMembership.objects.create(
        workspace=ws, user=owner, role=WorkspaceMembership.Role.OWNER
    )
    client = _login_client("owner.keys@fintech.et")
    path = f"/api/workspaces/{ws.id}/api-keys"

    resp = _request_with_csrf(
        client,
        "post",
        path,
        {
            "name": "  Local Dev Sandbox  ",
            "environment": "TEST",
            "scopes": ["sending_access"],
        },
    )
    assert resp.status_code == 201
    data = resp.json()
    secret = data["secret"]
    assert secret.startswith("lk_test_")
    assert len(secret) == 40
    assert data["prefix"] == secret[:16]
    assert data["name"] == "Local Dev Sandbox"
    assert data["environment"] == "TEST"
    assert data["scopes"] == ["sending_access"]
    assert data["created_by_email"] == "owner.keys@fintech.et"
    assert data["last_used_at"] is None
    assert data["expires_at"] is None
    assert data["revoked_at"] is None
    assert "key_hash" not in data

    key = ApiKey.objects.get(pk=uuid.UUID(data["id"]))
    pepper_version, pepper = get_current_pepper()
    assert key.workspace_id == ws.id
    assert key.pepper_version == pepper_version
    assert key.key_hash == hmac_sha256_hex(secret, pepper)
    assert key.prefix == secret[:16]

    listed = client.get(path)
    assert listed.status_code == 200
    rows = listed.json()
    assert len(rows) == 1
    assert rows[0]["prefix"] == data["prefix"]
    assert "secret" not in rows[0]
    assert "key_hash" not in rows[0]

    detail = client.get(f"/api/workspaces/{ws.id}")
    assert detail.status_code == 200
    assert detail.json()["api_key_count"] == 1

    assert AuditEvent.objects.for_workspace(ws.id).filter(action="api_key.created").exists()


@pytest.mark.django_db
def test_full_access_requires_admin_or_owner() -> None:
    """DEVELOPER may mint sending_access keys, but never full_access or any revoke."""
    owner = _make_verified_user("owner.scopes@fintech.et")
    admin = _make_verified_user("admin.scopes@fintech.et")
    dev = _make_verified_user("dev.scopes@fintech.et")
    ws = Workspace.objects.create(name="Scopes Org", status=Workspace.Status.ACTIVE)
    WorkspaceMembership.objects.create(
        workspace=ws, user=owner, role=WorkspaceMembership.Role.OWNER
    )
    WorkspaceMembership.objects.create(
        workspace=ws, user=admin, role=WorkspaceMembership.Role.ADMIN
    )
    WorkspaceMembership.objects.create(
        workspace=ws, user=dev, role=WorkspaceMembership.Role.DEVELOPER
    )
    path = f"/api/workspaces/{ws.id}/api-keys"

    dev_client = _login_client("dev.scopes@fintech.et")
    allowed = _request_with_csrf(
        dev_client,
        "post",
        path,
        {"name": "Dev Sending", "environment": "LIVE", "scopes": ["sending_access"]},
    )
    assert allowed.status_code == 201
    assert allowed.json()["secret"].startswith("lk_live_")

    denied = _request_with_csrf(
        dev_client,
        "post",
        path,
        {"name": "Dev Full", "environment": "LIVE", "scopes": ["full_access"]},
    )
    assert denied.status_code == 403
    assert denied.json()["code"] == "INSUFFICIENT_ROLE"
    assert denied.json()["details"]["required_roles"] == ["ADMIN", "OWNER"]

    dev_key_id = allowed.json()["id"]
    dev_revoke_sending = _request_with_csrf(dev_client, "delete", f"{path}/{dev_key_id}")
    assert dev_revoke_sending.status_code == 403
    assert dev_revoke_sending.json()["code"] == "INSUFFICIENT_ROLE"
    assert dev_revoke_sending.json()["details"]["required_roles"] == ["ADMIN", "OWNER"]

    admin_client = _login_client("admin.scopes@fintech.et")
    admin_full = _request_with_csrf(
        admin_client,
        "post",
        path,
        {"name": "Admin Full", "environment": "LIVE", "scopes": ["full_access"]},
    )
    assert admin_full.status_code == 201
    admin_key_id = admin_full.json()["id"]

    dev_revoke = _request_with_csrf(dev_client, "delete", f"{path}/{admin_key_id}")
    assert dev_revoke.status_code == 403
    assert dev_revoke.json()["code"] == "INSUFFICIENT_ROLE"

    admin_revoke = _request_with_csrf(admin_client, "delete", f"{path}/{admin_key_id}")
    assert admin_revoke.status_code == 204

    admin_revoke_dev_sending = _request_with_csrf(admin_client, "delete", f"{path}/{dev_key_id}")
    assert admin_revoke_dev_sending.status_code == 204

    owner_client = _login_client("owner.scopes@fintech.et")
    owner_full = _request_with_csrf(
        owner_client,
        "post",
        path,
        {"name": "Owner Full", "environment": "LIVE", "scopes": ["full_access", "full_access"]},
    )
    assert owner_full.status_code == 201
    assert owner_full.json()["scopes"] == ["full_access"]


@pytest.mark.django_db
def test_viewer_and_accountant_cannot_manage_keys() -> None:
    """VIEWER and ACCOUNTANT are denied listing, minting, and revoking keys."""
    owner = _make_verified_user("owner.lowrole@fintech.et")
    ws = Workspace.objects.create(name="Low Role Org", status=Workspace.Status.ACTIVE)
    WorkspaceMembership.objects.create(
        workspace=ws, user=owner, role=WorkspaceMembership.Role.OWNER
    )
    _add_member(
        workspace=ws, email="viewer.lowrole@fintech.et", role=WorkspaceMembership.Role.VIEWER
    )
    _add_member(
        workspace=ws,
        email="acct.lowrole@fintech.et",
        role=WorkspaceMembership.Role.ACCOUNTANT,
    )
    existing = _store_key(
        workspace=ws,
        created_by=owner,
        raw_key=_create_raw_key(),
        scopes=[ApiKey.Scope.SENDING_ACCESS],
    )
    path = f"/api/workspaces/{ws.id}/api-keys"

    for email in ("viewer.lowrole@fintech.et", "acct.lowrole@fintech.et"):
        client = _login_client(email)

        listed = client.get(path)
        assert listed.status_code == 403
        assert listed.json()["code"] == "PERMISSION_DENIED"

        created = _request_with_csrf(
            client,
            "post",
            path,
            {"name": "Nope", "environment": "TEST", "scopes": ["sending_access"]},
        )
        assert created.status_code == 403
        assert created.json()["code"] == "PERMISSION_DENIED"

        revoked = _request_with_csrf(client, "delete", f"{path}/{existing.id}")
        assert revoked.status_code == 403
        assert revoked.json()["code"] == "PERMISSION_DENIED"

    existing.refresh_from_db()
    assert existing.revoked_at is None


@pytest.mark.django_db
def test_revoke_is_idempotent_audited_and_tenant_scoped() -> None:
    """Revoking logs `api_key.revoked`, repeats cleanly, and never crosses workspaces."""
    owner = _make_verified_user("owner.revoke@fintech.et")
    ws = Workspace.objects.create(name="Revoke Org", status=Workspace.Status.ACTIVE)
    WorkspaceMembership.objects.create(
        workspace=ws, user=owner, role=WorkspaceMembership.Role.OWNER
    )
    client = _login_client("owner.revoke@fintech.et")
    path = f"/api/workspaces/{ws.id}/api-keys"

    created = _request_with_csrf(
        client,
        "post",
        path,
        {"name": "Prod Key", "environment": "LIVE", "scopes": ["sending_access"]},
    )
    assert created.status_code == 201
    key_id = created.json()["id"]

    revoked = _request_with_csrf(client, "delete", f"{path}/{key_id}")
    assert revoked.status_code == 204
    assert revoked.content == b""

    key = ApiKey.objects.get(pk=uuid.UUID(key_id))
    assert key.revoked_at is not None
    assert key.revoked_by == owner

    event = AuditEvent.objects.for_workspace(ws.id).get(action="api_key.revoked")
    assert event.target_id == key.id
    assert event.metadata["prefix"] == key.prefix
    assert event.metadata["during_status"] == Workspace.Status.ACTIVE
    assert "key_hash" not in event.metadata

    again = _request_with_csrf(client, "delete", f"{path}/{key_id}")
    assert again.status_code == 204
    assert AuditEvent.objects.for_workspace(ws.id).filter(action="api_key.revoked").count() == 1

    detail = client.get(f"/api/workspaces/{ws.id}")
    assert detail.json()["api_key_count"] == 0

    other_ws = Workspace.objects.create(name="Foreign Org")
    foreign_key = _store_key(
        workspace=other_ws,
        created_by=owner,
        raw_key=_create_raw_key(),
        scopes=[ApiKey.Scope.SENDING_ACCESS],
    )

    cross_id = _request_with_csrf(client, "delete", f"{path}/{foreign_key.id}")
    assert cross_id.status_code == 404
    assert cross_id.json()["code"] == "NOT_FOUND"
    foreign_key.refresh_from_db()
    assert foreign_key.revoked_at is None

    cross_ws = _request_with_csrf(
        client, "delete", f"/api/workspaces/{other_ws.id}/api-keys/{key_id}"
    )
    assert cross_ws.status_code == 404
    assert cross_ws.json()["code"] == "NOT_FOUND"


@pytest.mark.django_db
def test_suspended_allows_revoke_but_blocks_create_and_archived_blocks_writes() -> None:
    """`SUSPENDED` permits revocation only; `ARCHIVED` keeps reads but blocks every write."""
    owner = _make_verified_user("owner.susp.keys@fintech.et")
    ws = Workspace.objects.create(
        name="Suspended Keys",
        status=Workspace.Status.SUSPENDED,
        suspended_reason=Workspace.SuspendedReason.PAYMENT_FAILED,
    )
    WorkspaceMembership.objects.create(
        workspace=ws, user=owner, role=WorkspaceMembership.Role.OWNER
    )
    key = _store_key(
        workspace=ws,
        created_by=owner,
        raw_key=_create_raw_key(),
        scopes=[ApiKey.Scope.SENDING_ACCESS],
    )
    client = _login_client("owner.susp.keys@fintech.et")
    path = f"/api/workspaces/{ws.id}/api-keys"

    blocked_create = _request_with_csrf(
        client,
        "post",
        path,
        {"name": "New", "environment": "TEST", "scopes": ["sending_access"]},
    )
    assert blocked_create.status_code == 403
    assert blocked_create.json()["code"] == "WORKSPACE_DISABLED"

    revoked = _request_with_csrf(client, "delete", f"{path}/{key.id}")
    assert revoked.status_code == 204
    event = AuditEvent.objects.for_workspace(ws.id).get(action="api_key.revoked")
    assert event.metadata["during_status"] == Workspace.Status.SUSPENDED

    archived_key = _store_key(
        workspace=ws,
        created_by=owner,
        raw_key=_create_raw_key(),
        scopes=[ApiKey.Scope.SENDING_ACCESS],
    )
    ws.status = Workspace.Status.ARCHIVED
    ws.save(update_fields=["status", "updated_at"])

    listed = client.get(path)
    assert listed.status_code == 200
    assert any(row["id"] == str(archived_key.id) for row in listed.json())

    archived = _request_with_csrf(client, "delete", f"{path}/{archived_key.id}")
    assert archived.status_code == 403
    assert archived.json()["code"] == "WORKSPACE_DISABLED"
    assert archived.json()["details"]["status"] == Workspace.Status.ARCHIVED
    archived_key.refresh_from_db()
    assert archived_key.revoked_at is None


@pytest.mark.django_db
def test_create_validation_errors() -> None:
    """Invalid environment, unknown, empty or two scopes, and blank names return `400`."""
    owner = _make_verified_user("owner.validate.keys@fintech.et")
    ws = Workspace.objects.create(name="Validate Org", status=Workspace.Status.ACTIVE)
    WorkspaceMembership.objects.create(
        workspace=ws, user=owner, role=WorkspaceMembership.Role.OWNER
    )
    client = _login_client("owner.validate.keys@fintech.et")
    path = f"/api/workspaces/{ws.id}/api-keys"

    bad_env = _request_with_csrf(
        client,
        "post",
        path,
        {"name": "X", "environment": "PROD", "scopes": ["sending_access"]},
    )
    assert bad_env.status_code == 400
    assert bad_env.json()["code"] == "VALIDATION_ERROR"
    assert "environment" in bad_env.json()["details"]

    bad_scope = _request_with_csrf(
        client,
        "post",
        path,
        {"name": "X", "environment": "LIVE", "scopes": ["admin_access"]},
    )
    assert bad_scope.status_code == 400
    assert "scopes" in bad_scope.json()["details"]

    empty_scopes = _request_with_csrf(
        client,
        "post",
        path,
        {"name": "X", "environment": "LIVE", "scopes": []},
    )
    assert empty_scopes.status_code == 400
    assert "scopes" in empty_scopes.json()["details"]

    # ADR-0017: one access level per key, so both together is refused.
    both_scopes = _request_with_csrf(
        client,
        "post",
        path,
        {"name": "X", "environment": "LIVE", "scopes": ["sending_access", "full_access"]},
    )
    assert both_scopes.status_code == 400
    assert both_scopes.json()["code"] == "VALIDATION_ERROR"
    assert "scopes" in both_scopes.json()["details"]
    assert not ApiKey.objects.filter(workspace=ws).exists()

    blank_name = _request_with_csrf(
        client,
        "post",
        path,
        {"name": "   ", "environment": "LIVE", "scopes": ["sending_access"]},
    )
    assert blank_name.status_code == 400
    assert "name" in blank_name.json()["details"]

    for bad_days in (0, -1, 3651):
        bad_expiry = _request_with_csrf(
            client,
            "post",
            path,
            {
                "name": "X",
                "environment": "LIVE",
                "scopes": ["sending_access"],
                "expires_in_days": bad_days,
            },
        )
        assert bad_expiry.status_code == 400
        assert "expires_in_days" in bad_expiry.json()["details"]

    assert ApiKey.objects.for_workspace(ws.id).count() == 0


@pytest.mark.django_db
def test_expiry_presets_custom_and_never() -> None:
    """Creation accepts 30/60/90/custom day counts and defaults to no expiry."""
    owner = _make_verified_user("owner.expiry@fintech.et")
    ws = Workspace.objects.create(name="Expiry Org", status=Workspace.Status.ACTIVE)
    WorkspaceMembership.objects.create(
        workspace=ws, user=owner, role=WorkspaceMembership.Role.OWNER
    )
    client = _login_client("owner.expiry@fintech.et")
    path = f"/api/workspaces/{ws.id}/api-keys"

    first_key_id: str | None = None
    for days in (30, 60, 90, 7):
        before = timezone.now()
        resp = _request_with_csrf(
            client,
            "post",
            path,
            {
                "name": f"Key {days}",
                "environment": "LIVE",
                "scopes": ["sending_access"],
                "expires_in_days": days,
            },
        )
        after = timezone.now()
        assert resp.status_code == 201
        if days == 30:
            first_key_id = resp.json()["id"]
        expires_at = datetime.fromisoformat(resp.json()["expires_at"].replace("Z", "+00:00"))
        assert before + timedelta(days=days) <= expires_at
        assert expires_at <= after + timedelta(days=days) + timedelta(seconds=1)

    never = _request_with_csrf(
        client,
        "post",
        path,
        {"name": "Never", "environment": "TEST", "scopes": ["sending_access"]},
    )
    assert never.status_code == 201
    assert never.json()["expires_at"] is None

    explicit_null = _request_with_csrf(
        client,
        "post",
        path,
        {
            "name": "Explicit Null",
            "environment": "TEST",
            "scopes": ["sending_access"],
            "expires_in_days": None,
        },
    )
    assert explicit_null.status_code == 201
    assert explicit_null.json()["expires_at"] is None

    events = AuditEvent.objects.for_workspace(ws.id).filter(action="api_key.created")
    assert events.count() == 6
    assert first_key_id is not None
    first_event = events.get(target_id=uuid.UUID(first_key_id))
    assert first_event.metadata["expires_in_days"] == 30
    assert first_event.metadata["expires_at"] is not None


@pytest.mark.django_db
def test_expired_key_is_listed_but_fails_authentication() -> None:
    """An expired key stays visible in the list but authenticates like a revoked key."""
    owner = _make_verified_user("owner.expired@fintech.et")
    ws = Workspace.objects.create(name="Expired Org", status=Workspace.Status.ACTIVE)
    WorkspaceMembership.objects.create(
        workspace=ws, user=owner, role=WorkspaceMembership.Role.OWNER
    )
    raw_key = _create_raw_key()
    key = _store_key(
        workspace=ws,
        created_by=owner,
        raw_key=raw_key,
        scopes=[ApiKey.Scope.SENDING_ACCESS],
        expires_at=timezone.now() - timedelta(days=1),
    )
    client = _login_client("owner.expired@fintech.et")

    listed = client.get(f"/api/workspaces/{ws.id}/api-keys")
    assert listed.status_code == 200
    row = next(item for item in listed.json() if item["id"] == str(key.id))
    assert row["expires_at"] is not None

    factory = APIRequestFactory()
    request = Request(
        factory.get("/v1/emails", HTTP_AUTHORIZATION=f"Bearer {raw_key}"),
    )
    with pytest.raises(AuthenticationFailed) as expired:
        ApiKeyAuthentication().authenticate(request)
    assert expired.value.get_codes() == "INVALID_API_KEY"


@pytest.mark.django_db
def test_sandbox_key_resolves_as_test_environment() -> None:
    """`lk_test_` keys authenticate through the same bearer plane as live keys."""
    owner = _make_verified_user("owner.sandbox@fintech.et")
    ws = Workspace.objects.create(name="Sandbox Org", status=Workspace.Status.ACTIVE)
    WorkspaceMembership.objects.create(
        workspace=ws, user=owner, role=WorkspaceMembership.Role.OWNER
    )
    raw_key = _create_raw_key(ApiKey.Environment.TEST)
    key = _store_key(
        workspace=ws,
        created_by=owner,
        raw_key=raw_key,
        scopes=[ApiKey.Scope.SENDING_ACCESS],
        environment=ApiKey.Environment.TEST,
    )

    factory = APIRequestFactory()
    resolved = ApiKeyAuthentication().authenticate(
        Request(factory.get("/v1/emails", HTTP_AUTHORIZATION=f"Bearer {raw_key}")),
    )
    assert resolved is not None
    assert resolved[1].id == key.id
    assert resolved[1].environment == ApiKey.Environment.TEST


@pytest.mark.django_db
def test_old_pepper_key_still_authenticates(settings: Any) -> None:
    """Keys hashed with a previous active pepper keep working after rotation."""
    owner = _make_verified_user("owner.pepper@fintech.et")
    ws = Workspace.objects.create(name="Pepper Org", status=Workspace.Status.ACTIVE)
    WorkspaceMembership.objects.create(
        workspace=ws, user=owner, role=WorkspaceMembership.Role.OWNER
    )
    old_pepper = b"old-test-pepper"
    new_pepper = b"new-test-pepper"
    settings.SERVER_PEPPERS = {1: old_pepper, 2: new_pepper}
    settings.CURRENT_PEPPER_VERSION = 2

    raw_key = _create_raw_key()
    key = _store_key(
        workspace=ws,
        created_by=owner,
        raw_key=raw_key,
        scopes=[ApiKey.Scope.SENDING_ACCESS],
        pepper_version=1,
        pepper=old_pepper,
    )

    factory = APIRequestFactory()
    resolved = ApiKeyAuthentication().authenticate(
        Request(factory.get("/v1/emails", HTTP_AUTHORIZATION=f"Bearer {raw_key}")),
    )
    assert resolved is not None
    assert resolved[1].id == key.id


@pytest.mark.django_db
def test_denied_management_attempts_are_audited() -> None:
    """Role and lifecycle denials are visible in the workspace audit trail."""
    owner = _make_verified_user("owner.denied@fintech.et")
    developer = _make_verified_user("dev.denied@fintech.et")
    viewer = _make_verified_user("viewer.denied@fintech.et")
    ws = Workspace.objects.create(name="Denied Org", status=Workspace.Status.ACTIVE)
    WorkspaceMembership.objects.create(
        workspace=ws, user=owner, role=WorkspaceMembership.Role.OWNER
    )
    WorkspaceMembership.objects.create(
        workspace=ws, user=developer, role=WorkspaceMembership.Role.DEVELOPER
    )
    WorkspaceMembership.objects.create(
        workspace=ws, user=viewer, role=WorkspaceMembership.Role.VIEWER
    )
    existing = _store_key(
        workspace=ws,
        created_by=owner,
        raw_key=_create_raw_key(),
        scopes=[ApiKey.Scope.SENDING_ACCESS],
    )
    owner_client = _login_client("owner.denied@fintech.et")
    dev_client = _login_client("dev.denied@fintech.et")
    viewer_client = _login_client("viewer.denied@fintech.et")
    path = f"/api/workspaces/{ws.id}/api-keys"

    viewer_create = _request_with_csrf(
        viewer_client,
        "post",
        path,
        {"name": "Viewer Key", "environment": "LIVE", "scopes": ["sending_access"]},
    )
    assert viewer_create.status_code == 403
    assert viewer_create.json()["code"] == "PERMISSION_DENIED"

    dev_full = _request_with_csrf(
        dev_client,
        "post",
        path,
        {"name": "Dev Full", "environment": "LIVE", "scopes": ["full_access"]},
    )
    assert dev_full.status_code == 403
    assert dev_full.json()["code"] == "INSUFFICIENT_ROLE"

    dev_revoke = _request_with_csrf(dev_client, "delete", f"{path}/{existing.id}")
    assert dev_revoke.status_code == 403
    assert dev_revoke.json()["code"] == "INSUFFICIENT_ROLE"

    ws.status = Workspace.Status.SUSPENDED
    ws.suspended_reason = Workspace.SuspendedReason.PAYMENT_FAILED
    ws.save(update_fields=["status", "suspended_reason", "updated_at"])
    suspended_create = _request_with_csrf(
        owner_client,
        "post",
        path,
        {"name": "Suspended Key", "environment": "TEST", "scopes": ["sending_access"]},
    )
    assert suspended_create.status_code == 403
    assert suspended_create.json()["code"] == "WORKSPACE_DISABLED"

    ws.status = Workspace.Status.ARCHIVED
    ws.save(update_fields=["status", "updated_at"])
    archived_delete = _request_with_csrf(owner_client, "delete", f"{path}/{existing.id}")
    assert archived_delete.status_code == 403
    assert archived_delete.json()["code"] == "WORKSPACE_DISABLED"

    events = AuditEvent.objects.for_workspace(ws.id)
    create_denied = events.filter(action="api_key.create_denied")
    revoke_denied = events.filter(action="api_key.revoke_denied")
    assert create_denied.count() == 3
    assert revoke_denied.count() == 2

    viewer_event = create_denied.get(actor=viewer)
    assert viewer_event.metadata["reason"] == "PERMISSION_DENIED"
    assert viewer_event.metadata["during_status"] == Workspace.Status.ACTIVE
    assert viewer_event.metadata["requested_environment"] == "LIVE"
    assert viewer_event.metadata["requested_scopes"] == ["sending_access"]

    dev_create_event = create_denied.get(actor=developer)
    assert dev_create_event.metadata["reason"] == "INSUFFICIENT_ROLE"
    assert dev_create_event.metadata["required_roles"] == ["ADMIN", "OWNER"]

    dev_revoke_event = revoke_denied.get(actor=developer)
    assert dev_revoke_event.metadata["reason"] == "INSUFFICIENT_ROLE"
    assert dev_revoke_event.metadata["requested_key_id"] == str(existing.id)

    suspended_event = create_denied.get(actor=owner)
    assert suspended_event.metadata["reason"] == "WORKSPACE_DISABLED"
    assert suspended_event.metadata["during_status"] == Workspace.Status.SUSPENDED

    archived_event = revoke_denied.get(actor=owner)
    assert archived_event.metadata["reason"] == "WORKSPACE_DISABLED"
    assert archived_event.metadata["during_status"] == Workspace.Status.ARCHIVED

    for event in events:
        assert "secret" not in event.metadata
        assert "key_hash" not in event.metadata


@pytest.mark.django_db
def test_api_key_authentication_resolves_and_rejects() -> None:
    """The bearer plane resolves active keys, rejects bad/revoked ones, and throttles writes."""
    owner = _make_verified_user("owner.bearer@fintech.et")
    ws = Workspace.objects.create(
        name="Bearer Org",
        status=Workspace.Status.SUSPENDED,
        suspended_reason=Workspace.SuspendedReason.PAYMENT_FAILED,
    )
    WorkspaceMembership.objects.create(
        workspace=ws, user=owner, role=WorkspaceMembership.Role.OWNER
    )
    raw_key = _create_raw_key()
    key = _store_key(
        workspace=ws,
        created_by=owner,
        raw_key=raw_key,
        scopes=[ApiKey.Scope.SENDING_ACCESS],
    )

    factory = APIRequestFactory()

    def _authenticate(header: str | None) -> Any:
        if header is None:
            django_request = factory.get("/v1/emails")
        else:
            django_request = factory.get("/v1/emails", HTTP_AUTHORIZATION=header)
        return ApiKeyAuthentication().authenticate(Request(django_request))

    resolved = _authenticate(f"Bearer {raw_key}")
    assert resolved is not None
    user_obj, auth_key = resolved
    assert user_obj is None
    assert auth_key.id == key.id

    ctx = auth_key.to_workspace_ctx()
    assert ctx.workspace_id == ws.id
    assert ctx.role is None
    assert ctx.status == Workspace.Status.SUSPENDED
    assert ctx.is_disabled is True
    assert ctx.suspended_reason == Workspace.SuspendedReason.PAYMENT_FAILED

    assert _authenticate(None) is None
    assert _authenticate("Token abc") is None

    with pytest.raises(AuthenticationFailed) as wrong_prefix:
        _authenticate(f"Bearer pk_live_{secrets.token_hex(16)}")
    assert wrong_prefix.value.get_codes() == "INVALID_API_KEY"

    with pytest.raises(AuthenticationFailed):
        _authenticate(f"Bearer lk_live_{secrets.token_hex(16)}")

    key.refresh_from_db()
    first_used_at = key.last_used_at
    assert first_used_at is not None

    _authenticate(f"Bearer {raw_key}")
    key.refresh_from_db()
    assert key.last_used_at == first_used_at

    stale = first_used_at - timedelta(minutes=10)
    ApiKey.objects.filter(pk=key.pk).update(last_used_at=stale)
    _authenticate(f"Bearer {raw_key}")
    key.refresh_from_db()
    assert key.last_used_at is not None
    assert key.last_used_at > stale

    key.revoked_at = timezone.now()
    key.save(update_fields=["revoked_at", "updated_at"])
    with pytest.raises(AuthenticationFailed):
        _authenticate(f"Bearer {raw_key}")
