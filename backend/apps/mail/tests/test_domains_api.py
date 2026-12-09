"""Dashboard Domains endpoints (docs/features/mail/domains.md)."""

from __future__ import annotations

import uuid
from collections.abc import Callable
from datetime import timedelta
from typing import Any

import pytest
from django.utils import timezone
from rest_framework.test import APIClient

from apps.mail.features.domains import ses, tasks
from apps.mail.models import Domain

pytestmark = pytest.mark.django_db

S = Domain.Status


@pytest.fixture(autouse=True)
def fake_ses(monkeypatch: pytest.MonkeyPatch) -> dict[str, str]:
    """Amazon SES stand-in: fixed tokens and a chosen DKIM status; no cleanup jobs run."""
    answer = {"status": "PENDING"}
    monkeypatch.setattr(ses, "create_identity", lambda name: ("t1", "t2", "t3"))
    monkeypatch.setattr(
        ses, "get_dkim_state", lambda name: ses.DkimState(status=answer["status"], tokens=())
    )
    monkeypatch.setattr(tasks.delete_ses_identity, "delay", lambda name: None)
    return answer


@pytest.fixture
def workspace(make_workspace: Callable[..., Any]) -> Any:
    return make_workspace(sending_domain=None)


def _client(user: Any) -> APIClient:
    client = APIClient(enforce_csrf_checks=True)
    client.force_login(user)
    client.get("/api/auth/csrf")
    client.credentials(HTTP_X_CSRFTOKEN=client.cookies["csrftoken"].value)
    return client


def _url(workspace: Any, domain_id: Any = None, verify: bool = False) -> str:
    url = f"/api/workspaces/{workspace.id}/domains"
    if domain_id is not None:
        url += f"/{domain_id}"
    if verify:
        url += "/verify"
    return url


def _domain(workspace: Any, name: str = "mail.addispay.et", status: str = S.PENDING) -> Domain:
    domain: Domain = Domain.objects.create(
        workspace=workspace, name=name, status=status, dkim_tokens=["t1", "t2", "t3"]
    )
    return domain


def test_developer_adds_a_domain_and_gets_its_records(
    workspace: Any, make_member: Callable[..., Any]
) -> None:
    client = _client(make_member(workspace, "DEVELOPER"))

    resp = client.post(_url(workspace), {"name": "Mail.AddisPay.ET."}, format="json")

    assert resp.status_code == 201
    body = resp.json()
    assert body["name"] == "mail.addispay.et"
    assert body["status"] == "PENDING"
    assert body["verified_at"] is None
    assert body["records"][0] == {
        "purpose": "dkim",
        "required": True,
        "type": "CNAME",
        "name": "t1._domainkey.mail.addispay.et",
        "value": "t1.dkim.amazonses.com",
    }
    assert [r["purpose"] for r in body["records"]] == ["dkim", "dkim", "dkim", "dmarc"]
    assert body["records"][3] == {
        "purpose": "dmarc",
        "required": False,
        "type": "TXT",
        "name": "_dmarc.mail.addispay.et",
        "value": "v=DMARC1; p=none;",
    }


@pytest.mark.parametrize("role", ["OWNER", "ADMIN", "DEVELOPER", "VIEWER", "ACCOUNTANT"])
def test_every_member_can_list_and_read_domains(
    workspace: Any, make_member: Callable[..., Any], role: str
) -> None:
    domain = _domain(workspace)
    client = _client(make_member(workspace, role))

    listed = client.get(_url(workspace))
    single = client.get(_url(workspace, domain.id))

    assert listed.status_code == 200
    assert [d["id"] for d in listed.json()] == [str(domain.id)]
    assert single.status_code == 200
    assert single.json()["name"] == "mail.addispay.et"


@pytest.mark.parametrize("role", ["VIEWER", "ACCOUNTANT"])
def test_viewers_and_accountants_cannot_change_domains(
    workspace: Any, make_member: Callable[..., Any], role: str
) -> None:
    domain = _domain(workspace)
    client = _client(make_member(workspace, role))

    add = client.post(_url(workspace), {"name": "other.addispay.et"}, format="json")
    verify = client.post(_url(workspace, domain.id, verify=True))
    delete = client.delete(_url(workspace, domain.id))

    for resp in (add, verify, delete):
        assert resp.status_code == 403
        assert resp.json()["code"] == "PERMISSION_DENIED"
    assert Domain.objects.count() == 1


def test_developer_cannot_delete_but_admin_can(
    workspace: Any, make_member: Callable[..., Any]
) -> None:
    domain = _domain(workspace, status=S.VERIFIED)

    denied = _client(make_member(workspace, "DEVELOPER")).delete(_url(workspace, domain.id))
    allowed = _client(make_member(workspace, "ADMIN")).delete(_url(workspace, domain.id))

    assert denied.status_code == 403
    assert denied.json()["code"] == "INSUFFICIENT_ROLE"
    assert denied.json()["details"]["required_roles"] == ["ADMIN", "OWNER"]
    assert allowed.status_code == 204
    assert not Domain.objects.exists()


def test_verify_returns_the_new_state_then_rate_limits(
    workspace: Any, make_member: Callable[..., Any], fake_ses: dict[str, str]
) -> None:
    domain = _domain(workspace)
    Domain.objects.filter(pk=domain.pk).update(
        last_checked_at=timezone.now() - timedelta(minutes=5)
    )
    fake_ses["status"] = "SUCCESS"
    client = _client(make_member(workspace, "DEVELOPER"))

    first = client.post(_url(workspace, domain.id, verify=True))
    second = client.post(_url(workspace, domain.id, verify=True))

    assert first.status_code == 200
    assert first.json()["status"] == "VERIFIED"
    assert first.json()["verified_at"] is not None
    assert second.status_code == 429
    assert second.json()["code"] == "RATE_LIMITED"
    assert 1 <= int(second["Retry-After"]) <= 10


@pytest.mark.parametrize(
    ("name", "message_part"),
    [("localhost", "full domain"), ("10.0.0.1", "IP address"), ("lakio.et", "cannot be used")],
)
def test_invalid_names_are_a_validation_error(
    workspace: Any, make_member: Callable[..., Any], name: str, message_part: str
) -> None:
    resp = _client(make_member(workspace)).post(_url(workspace), {"name": name}, format="json")

    assert resp.status_code == 400
    assert resp.json()["code"] == "VALIDATION_ERROR"
    assert message_part in resp.json()["details"]["name"][0]


def test_same_name_twice_and_a_name_held_elsewhere_are_conflicts(
    make_workspace: Callable[..., Any], make_member: Callable[..., Any]
) -> None:
    holder = make_workspace(name="Holder Co", sending_domain=None)
    _domain(holder, name="addispay.et", status=S.VERIFIED)
    workspace = make_workspace(name="Mine", sending_domain=None)
    _domain(workspace, name="mail.addispay.et")
    client = _client(make_member(workspace))

    again = client.post(_url(workspace), {"name": "mail.addispay.et"}, format="json")
    taken = client.post(_url(workspace), {"name": "addispay.et"}, format="json")

    assert again.status_code == 409
    assert again.json()["code"] == "DOMAIN_ALREADY_ADDED"
    assert taken.status_code == 409
    assert taken.json()["code"] == "DOMAIN_UNAVAILABLE"
    assert "Holder Co" not in str(taken.json())


def test_ses_down_is_a_503(
    workspace: Any, make_member: Callable[..., Any], monkeypatch: pytest.MonkeyPatch
) -> None:
    def _down(name: str) -> tuple[str, ...]:
        raise ses.SesUnavailableError("down")

    monkeypatch.setattr(ses, "create_identity", _down)

    resp = _client(make_member(workspace)).post(
        _url(workspace), {"name": "mail.addispay.et"}, format="json"
    )

    assert resp.status_code == 503
    assert resp.json()["code"] == "SES_UNAVAILABLE"
    assert not Domain.objects.exists()


def test_another_workspaces_domain_is_not_found_on_every_route(
    make_workspace: Callable[..., Any], make_member: Callable[..., Any]
) -> None:
    owner = make_workspace(name="Owner", sending_domain=None)
    domain = _domain(owner)
    mine = make_workspace(name="Mine", sending_domain=None)
    client = _client(make_member(mine))

    responses = [
        client.get(_url(mine, domain.id)),
        client.post(_url(mine, domain.id, verify=True)),
        client.delete(_url(mine, domain.id)),
        client.get(_url(owner)),
    ]

    for resp in responses:
        assert resp.status_code == 404
    assert Domain.objects.filter(pk=domain.pk).exists()


def test_unknown_domain_id_is_not_found(workspace: Any, make_member: Callable[..., Any]) -> None:
    resp = _client(make_member(workspace)).get(_url(workspace, uuid.uuid4()))

    assert resp.status_code == 404


@pytest.mark.parametrize("status", ["SUSPENDED", "ARCHIVED"])
def test_disabled_workspace_can_read_but_not_change_domains(
    make_workspace: Callable[..., Any], make_member: Callable[..., Any], status: str
) -> None:
    workspace = make_workspace(status=status, sending_domain=None)
    domain = _domain(workspace)
    client = _client(make_member(workspace))

    assert client.get(_url(workspace)).status_code == 200
    for resp in (
        client.post(_url(workspace), {"name": "other.addispay.et"}, format="json"),
        client.post(_url(workspace, domain.id, verify=True)),
        client.delete(_url(workspace, domain.id)),
    ):
        assert resp.status_code == 403
        assert resp.json()["code"] == "WORKSPACE_DISABLED"


def test_sandbox_workspace_can_add_a_domain(
    make_workspace: Callable[..., Any], make_member: Callable[..., Any]
) -> None:
    workspace = make_workspace(status="SANDBOX", sending_domain=None)

    resp = _client(make_member(workspace)).post(
        _url(workspace), {"name": "mail.addispay.et"}, format="json"
    )

    assert resp.status_code == 201


def test_logged_out_requests_are_refused(workspace: Any) -> None:
    resp = APIClient().get(_url(workspace))

    assert resp.status_code in (401, 403)


def test_writes_need_a_csrf_token(workspace: Any, make_member: Callable[..., Any]) -> None:
    client = APIClient(enforce_csrf_checks=True)
    client.force_login(make_member(workspace))

    resp = client.post(_url(workspace), {"name": "mail.addispay.et"}, format="json")

    assert resp.status_code == 403
    assert not Domain.objects.exists()
