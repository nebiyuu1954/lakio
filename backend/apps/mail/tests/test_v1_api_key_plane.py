from __future__ import annotations

from collections.abc import Callable
from datetime import timedelta
from typing import Any

import pytest
from django.urls import path
from django.utils import timezone
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.test import APIClient
from rest_framework.views import APIView

from apps.mail.features.sending.authentication import (
    HasApiKey,
    V1ApiKeyAuthentication,
    get_principal,
)


class _WhoAmIView(APIView):
    """Echo the resolved principal; stands in for the real `/v1` endpoints."""

    authentication_classes = (V1ApiKeyAuthentication,)
    permission_classes = (HasApiKey,)

    def get(self, request: Request) -> Response:
        principal = get_principal(request)
        return Response(
            {
                "workspace_id": str(principal.workspace_id),
                "key_id": str(principal.key_id),
                "is_test": principal.is_test,
                "workspace_is_active": principal.workspace_is_active,
                "workspace_is_disabled": principal.workspace_is_disabled,
                "can_send": principal.has_any_scope("sending_access", "full_access"),
            }
        )

    def post(self, request: Request) -> Response:
        return self.get(request)


urlpatterns = [path("v1/whoami", _WhoAmIView.as_view())]

pytestmark = [pytest.mark.django_db, pytest.mark.urls(__name__)]


def _get(raw_key: str | None, method: str = "get") -> Any:
    client = APIClient(enforce_csrf_checks=True)
    headers = {"Authorization": f"Bearer {raw_key}"} if raw_key else {}
    return getattr(client, method)("/v1/whoami", headers=headers)


def test_live_key_resolves_its_workspace(
    make_workspace: Callable[..., Any], make_api_key: Callable[..., Any]
) -> None:
    workspace = make_workspace()
    raw, key = make_api_key(workspace)

    resp = _get(raw)

    assert resp.status_code == 200
    assert resp.json() == {
        "workspace_id": str(workspace.id),
        "key_id": str(key.id),
        "is_test": False,
        "workspace_is_active": True,
        "workspace_is_disabled": False,
        "can_send": True,
    }


def test_test_key_and_workspace_state_are_reported(
    make_workspace: Callable[..., Any], make_api_key: Callable[..., Any]
) -> None:
    sandbox_raw, _ = make_api_key(make_workspace(status="SANDBOX"), environment="TEST")
    suspended_raw, _ = make_api_key(make_workspace(status="SUSPENDED"))

    sandbox = _get(sandbox_raw).json()
    assert sandbox["is_test"] is True
    assert sandbox["workspace_is_active"] is False

    suspended = _get(suspended_raw).json()
    assert suspended["workspace_is_disabled"] is True


def test_scopes_are_reported(
    make_workspace: Callable[..., Any], make_api_key: Callable[..., Any]
) -> None:
    raw, _ = make_api_key(make_workspace(), scopes=[])
    assert _get(raw).json()["can_send"] is False


def test_missing_key_is_401_with_bearer_challenge() -> None:
    resp = _get(None)
    assert resp.status_code == 401
    assert resp.headers["WWW-Authenticate"].startswith("Bearer")


@pytest.mark.parametrize("raw", ["lk_live_doesnotexist", "pk_live_wrongprefix"])
def test_unknown_key_is_401_invalid_api_key(raw: str) -> None:
    resp = _get(raw)
    assert resp.status_code == 401
    assert resp.json()["code"] == "INVALID_API_KEY"


def test_revoked_and_expired_keys_are_401(
    make_workspace: Callable[..., Any], make_api_key: Callable[..., Any]
) -> None:
    workspace = make_workspace()
    revoked, _ = make_api_key(workspace, revoked_at=timezone.now())
    expired, _ = make_api_key(workspace, expires_at=timezone.now() - timedelta(days=1))

    for raw in (revoked, expired):
        resp = _get(raw)
        assert resp.status_code == 401
        assert resp.json()["code"] == "INVALID_API_KEY"


def test_dashboard_session_is_ignored_on_v1(
    make_workspace: Callable[..., Any], django_user_model: Any
) -> None:
    make_workspace()
    user = django_user_model.objects.create_user(
        email="member@addispay.et", password="StrongPassword123!"
    )
    client = APIClient(enforce_csrf_checks=True)
    client.force_login(user)

    resp = client.get("/v1/whoami")

    assert resp.status_code == 401


def test_key_requests_need_no_csrf_token(
    make_workspace: Callable[..., Any], make_api_key: Callable[..., Any]
) -> None:
    raw, _ = make_api_key(make_workspace())
    assert _get(raw, method="post").status_code == 200
