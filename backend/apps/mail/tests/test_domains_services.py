"""Sending domain rules, SES calls, and background jobs (docs/features/mail/domains.md)."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from datetime import timedelta
from typing import Any

import boto3
import pytest
from django.conf import settings as django_settings
from django.utils import timezone
from moto import mock_aws
from rest_framework.exceptions import NotFound

from apps.mail.features.domains import names, services, ses, tasks
from apps.mail.features.domains.names import InvalidDomainName, normalize_domain_name
from apps.mail.features.sending import tasks as sending_tasks
from apps.mail.models import Domain, Message

pytestmark = pytest.mark.django_db

S = Domain.Status


class FakeSes:
    """Stands in for Amazon SES: hands out tokens and answers with a chosen DKIM status."""

    def __init__(self) -> None:
        self.status = "PENDING"
        self.created: list[str] = []
        self.deleted: list[str] = []
        self.down = False
        self._counter = 0

    def create_identity(self, name: str) -> tuple[str, ...]:
        if self.down:
            raise ses.SesUnavailableError("down")
        self.created.append(name)
        self._counter += 1
        return tuple(f"tok{self._counter}{i}" for i in range(3))

    def get_dkim_state(self, name: str) -> ses.DkimState:
        if self.down:
            raise ses.SesUnavailableError("down")
        return ses.DkimState(status=self.status, tokens=())

    def delete_identity(self, name: str) -> None:
        if self.down:
            raise ses.SesUnavailableError("down")
        self.deleted.append(name)


@pytest.fixture
def fake_ses(monkeypatch: pytest.MonkeyPatch) -> FakeSes:
    fake = FakeSes()
    for attr in ("create_identity", "get_dkim_state", "delete_identity"):
        monkeypatch.setattr(ses, attr, getattr(fake, attr))
    return fake


@pytest.fixture
def workspace(make_workspace: Callable[..., Any]) -> Any:
    return make_workspace(sending_domain=None)


def _domain(workspace: Any, name: str = "mail.addispay.et", status: str = S.PENDING) -> Domain:
    domain: Domain = Domain.objects.create(
        workspace=workspace, name=name, status=status, dkim_tokens=["a", "b", "c"]
    )
    return domain


# --- Name rules -------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("Mail.AddisPay.ET", "mail.addispay.et"),
        ("addispay.et.", "addispay.et"),
        ("  addispay.et  ", "addispay.et"),
        ("Bücher.de", "xn--bcher-kva.de"),
    ],
)
def test_names_are_stored_in_one_form(raw: str, expected: str) -> None:
    assert normalize_domain_name(raw) == expected


@pytest.mark.parametrize(
    "raw",
    [
        "",
        "localhost",
        "192.168.0.1",
        "bad_name.et",
        "-start.et",
        "a..b.et",
        f"{'a' * 64}.et",
        f"{'a.' * 127}et",
        "lakio.et",
        "mail.lakio.et",
        "amazonses.com",
        "x.amazonaws.com",
    ],
)
def test_invalid_or_reserved_names_are_refused(raw: str) -> None:
    with pytest.raises(InvalidDomainName):
        names.normalize_domain_name(raw)


# --- Adding -----------------------------------------------------------------------------


def test_add_creates_a_pending_domain_with_three_records(
    workspace: Any, fake_ses: FakeSes, make_member: Callable[..., Any], audit_log: Any
) -> None:
    user = make_member(workspace, "DEVELOPER")

    domain = services.add_domain(workspace_id=workspace.id, actor=user, name="mail.addispay.et")

    assert domain.status == S.PENDING
    assert len(domain.dkim_tokens) == 3
    assert domain.created_by == user
    assert fake_ses.created == ["mail.addispay.et"]
    assert audit_log(workspace) == [("domain.added", {"name": "mail.addispay.et"})]


def test_adding_the_same_name_twice_in_a_workspace_is_refused(
    workspace: Any, fake_ses: FakeSes
) -> None:
    _domain(workspace, status=S.FAILED)

    with pytest.raises(services.DomainAlreadyAddedError):
        services.add_domain(workspace_id=workspace.id, actor=None, name="mail.addispay.et")


@pytest.mark.parametrize("holder_status", [S.PENDING, S.VERIFIED, S.DEGRADED])
def test_a_name_held_by_another_workspace_is_unavailable(
    make_workspace: Callable[..., Any], fake_ses: FakeSes, holder_status: str
) -> None:
    holder = make_workspace(name="Holder", sending_domain=None)
    _domain(holder, status=holder_status)
    other = make_workspace(name="Other", sending_domain=None)

    with pytest.raises(services.DomainUnavailableError) as caught:
        services.add_domain(workspace_id=other.id, actor=None, name="mail.addispay.et")

    assert "Holder" not in caught.value.message
    assert not Domain.objects.for_workspace(other).exists()
    assert fake_ses.created == []


def test_a_failed_claim_is_released_to_the_next_workspace(
    make_workspace: Callable[..., Any], fake_ses: FakeSes, audit_log: Any
) -> None:
    squatter = make_workspace(name="Squatter", sending_domain=None)
    stale = _domain(squatter, status=S.FAILED)
    owner = make_workspace(name="Owner", sending_domain=None)

    domain = services.add_domain(workspace_id=owner.id, actor=None, name="mail.addispay.et")

    assert domain.workspace_id == owner.id
    assert not Domain.objects.filter(pk=stale.pk).exists()
    assert audit_log(squatter) == [
        ("domain.released", {"name": "mail.addispay.et", "reason": "claimed"})
    ]


def test_subdomains_are_separate_names(
    make_workspace: Callable[..., Any], fake_ses: FakeSes
) -> None:
    production = make_workspace(name="Production", sending_domain=None)
    _domain(production, name="mail.addispay.et", status=S.VERIFIED)
    staging = make_workspace(name="Staging", sending_domain=None)

    domain = services.add_domain(workspace_id=staging.id, actor=None, name="test.addispay.et")

    assert domain.status == S.PENDING


def test_ses_down_on_add_writes_nothing(workspace: Any, fake_ses: FakeSes) -> None:
    fake_ses.down = True

    with pytest.raises(services.SesUnavailableError):
        services.add_domain(workspace_id=workspace.id, actor=None, name="mail.addispay.et")

    assert not Domain.objects.exists()


def test_a_workspace_holds_at_most_ten_domains(workspace: Any, fake_ses: FakeSes) -> None:
    for index in range(services.MAX_DOMAINS_PER_WORKSPACE):
        _domain(workspace, name=f"m{index}.addispay.et", status=S.VERIFIED)

    with pytest.raises(services.DomainLimitReachedError) as caught:
        services.add_domain(workspace_id=workspace.id, actor=None, name="extra.addispay.et")

    assert caught.value.details == {"limit": 10, "kind": "per_workspace"}
    assert fake_ses.created == []


def test_one_person_has_at_most_ten_pending_domains_across_workspaces(
    make_workspace: Callable[..., Any], make_member: Callable[..., Any], fake_ses: FakeSes
) -> None:
    first = make_workspace(name="First", sending_domain=None)
    person = make_member(first, role="OWNER")
    for index in range(services.MAX_PENDING_PER_USER):
        services.add_domain(workspace_id=first.id, actor=person, name=f"p{index}.addispay.et")
    # A fresh workspace does not lift the cap.
    second = make_workspace(name="Second", sending_domain=None)

    with pytest.raises(services.DomainLimitReachedError) as caught:
        services.add_domain(workspace_id=second.id, actor=person, name="more.addispay.et")

    assert caught.value.details == {"limit": 10, "kind": "pending_per_user"}
    # Once one verifies, there is room again.
    Domain.objects.filter(name="p0.addispay.et").update(status=S.VERIFIED)
    services.add_domain(workspace_id=second.id, actor=person, name="more.addispay.et")


def test_restarting_a_failed_domain_counts_toward_the_pending_cap(
    make_workspace: Callable[..., Any], make_member: Callable[..., Any], fake_ses: FakeSes
) -> None:
    workspace = make_workspace(name="First", sending_domain=None)
    other = make_workspace(name="Second", sending_domain=None)
    person = make_member(workspace, role="DEVELOPER")
    failed = services.add_domain(workspace_id=workspace.id, actor=person, name="late.addispay.et")
    Domain.objects.filter(pk=failed.pk).update(
        status=S.FAILED, last_checked_at=timezone.now() - timedelta(days=3)
    )
    for index in range(services.MAX_PENDING_PER_USER):
        services.add_domain(workspace_id=other.id, actor=person, name=f"p{index}.addispay.et")

    with pytest.raises(services.DomainLimitReachedError):
        services.verify_domain(workspace_id=workspace.id, actor=person, domain_id=failed.id)

    failed.refresh_from_db()
    assert failed.status == S.FAILED


# --- SES status mapping and state changes -----------------------------------------------


@pytest.mark.parametrize(
    ("current", "ses_status", "expected"),
    [
        (S.PENDING, "NOT_STARTED", S.PENDING),
        (S.PENDING, "PENDING", S.PENDING),
        (S.PENDING, "SUCCESS", S.VERIFIED),
        (S.PENDING, "TEMPORARY_FAILURE", S.PENDING),
        (S.PENDING, "FAILED", S.FAILED),
        (S.VERIFIED, "TEMPORARY_FAILURE", S.DEGRADED),
        (S.VERIFIED, "SUCCESS", S.VERIFIED),
        (S.VERIFIED, "FAILED", S.FAILED),
        (S.DEGRADED, "SUCCESS", S.VERIFIED),
        (S.DEGRADED, "TEMPORARY_FAILURE", S.DEGRADED),
        (S.DEGRADED, "FAILED", S.FAILED),
    ],
)
def test_ses_status_maps_to_a_lakio_state(current: str, ses_status: str, expected: str) -> None:
    assert services.next_status(current, ses_status) == expected


def test_verification_is_recorded_with_an_audit_event(workspace: Any, audit_log: Any) -> None:
    domain = _domain(workspace)

    domain = services.apply_dkim_state(domain, ses.DkimState("SUCCESS", ()), actor=None)

    assert domain.status == S.VERIFIED
    assert domain.verified_at is not None
    assert audit_log(workspace) == [
        (
            "domain.status_changed",
            {"name": "mail.addispay.et", "from_status": "PENDING", "to_status": "VERIFIED"},
        )
    ]


def test_an_older_answer_cannot_overwrite_a_newer_state(workspace: Any) -> None:
    stale_copy = _domain(workspace)
    Domain.objects.filter(pk=stale_copy.pk).update(status=S.VERIFIED)

    result = services.apply_dkim_state(stale_copy, ses.DkimState("FAILED", ()), actor=None)

    assert result.status == S.VERIFIED


# --- The "verify" button ----------------------------------------------------------------


def test_verify_asks_ses_and_is_rate_limited(workspace: Any, fake_ses: FakeSes) -> None:
    domain = _domain(workspace)
    fake_ses.status = "SUCCESS"

    result = services.verify_domain(workspace_id=workspace.id, actor=None, domain_id=domain.id)
    assert result.status == S.VERIFIED

    with pytest.raises(services.VerifyTooSoonError) as caught:
        services.verify_domain(workspace_id=workspace.id, actor=None, domain_id=domain.id)
    assert 1 <= caught.value.details["retry_after"] <= 10


def test_verify_works_again_after_the_cooldown(workspace: Any, fake_ses: FakeSes) -> None:
    domain = _domain(workspace)
    Domain.objects.filter(pk=domain.pk).update(
        last_checked_at=timezone.now() - timedelta(seconds=11)
    )

    result = services.verify_domain(workspace_id=workspace.id, actor=None, domain_id=domain.id)

    assert result.status == S.PENDING
    assert result.last_checked_at is not None


def test_verify_restarts_a_failed_domain_with_fresh_records(
    workspace: Any, fake_ses: FakeSes, audit_log: Any
) -> None:
    domain = _domain(workspace, status=S.FAILED)

    result = services.verify_domain(workspace_id=workspace.id, actor=None, domain_id=domain.id)

    assert result.status == S.PENDING
    assert result.dkim_tokens == ["tok10", "tok11", "tok12"]
    assert audit_log(workspace)[-1][1]["to_status"] == "PENDING"


def test_a_failed_domain_cannot_restart_if_another_workspace_took_the_name(
    make_workspace: Callable[..., Any], fake_ses: FakeSes
) -> None:
    first = make_workspace(name="First", sending_domain=None)
    failed = _domain(first, status=S.FAILED)
    second = make_workspace(name="Second", sending_domain=None)
    _domain(second, status=S.PENDING)

    with pytest.raises(services.DomainUnavailableError):
        services.verify_domain(workspace_id=first.id, actor=None, domain_id=failed.id)


def test_verify_of_another_workspaces_domain_is_not_found(
    make_workspace: Callable[..., Any], fake_ses: FakeSes
) -> None:
    owner = make_workspace(name="Owner", sending_domain=None)
    domain = _domain(owner)
    stranger = make_workspace(name="Stranger", sending_domain=None)

    with pytest.raises(NotFound):
        services.verify_domain(workspace_id=stranger.id, actor=None, domain_id=domain.id)


def test_ses_down_on_verify_leaves_the_state_alone(workspace: Any, fake_ses: FakeSes) -> None:
    domain = _domain(workspace)
    fake_ses.down = True

    with pytest.raises(services.SesUnavailableError):
        services.verify_domain(workspace_id=workspace.id, actor=None, domain_id=domain.id)

    domain.refresh_from_db()
    assert domain.status == S.PENDING


# --- Deleting ---------------------------------------------------------------------------


@pytest.mark.parametrize("role", ["DEVELOPER", "VIEWER", "ACCOUNTANT", None])
def test_only_admins_and_owners_may_delete(workspace: Any, role: str | None) -> None:
    domain = _domain(workspace, status=S.VERIFIED)

    with pytest.raises(services.InsufficientRoleError) as caught:
        services.delete_domain(
            workspace_id=workspace.id, actor=None, role=role, domain_id=domain.id
        )

    assert caught.value.details == {"required_roles": ["ADMIN", "OWNER"]}
    assert Domain.objects.filter(pk=domain.pk).exists()


@pytest.mark.parametrize("role", ["ADMIN", "OWNER"])
def test_delete_removes_the_domain_and_queues_the_ses_cleanup_after_commit(
    workspace: Any,
    make_member: Callable[..., Any],
    audit_log: Any,
    monkeypatch: pytest.MonkeyPatch,
    django_capture_on_commit_callbacks: Any,
    role: str,
) -> None:
    domain = _domain(workspace, status=S.VERIFIED)
    queued: list[str] = []
    monkeypatch.setattr(tasks.delete_ses_identity, "delay", queued.append)

    with django_capture_on_commit_callbacks(execute=True):
        services.delete_domain(
            workspace_id=workspace.id,
            actor=make_member(workspace, role),
            role=role,
            domain_id=domain.id,
        )

    assert not Domain.objects.filter(pk=domain.pk).exists()
    assert queued == ["mail.addispay.et"]
    assert audit_log(workspace) == [
        ("domain.deleted", {"name": "mail.addispay.et", "status": "VERIFIED"})
    ]


def test_deleting_a_domain_fails_queued_mail_and_keeps_sent_history(
    make_workspace: Callable[..., Any], monkeypatch: pytest.MonkeyPatch
) -> None:
    workspace = make_workspace()  # owns addispay.et, verified
    monkeypatch.setattr(tasks.delete_ses_identity, "delay", lambda name: None)
    fields: dict[str, Any] = {
        "workspace": workspace,
        "from_email": "otp@addispay.et",
        "to": ["abebe@example.com"],
        "subject": "Your login code",
        "text": "Your code is 482913",
    }
    sent = Message.objects.create(**fields, status=Message.Status.SENT)
    waiting = Message.objects.create(**fields)
    domain = Domain.objects.for_workspace(workspace).get(name="addispay.et")

    services.delete_domain(workspace_id=workspace.id, actor=None, role="OWNER", domain_id=domain.id)
    sending_tasks.send_message(str(workspace.id), str(waiting.id))

    waiting.refresh_from_db()
    sent.refresh_from_db()
    assert waiting.status == Message.Status.FAILED
    assert waiting.error_code == "DOMAIN_NOT_VERIFIED"
    assert sent.status == Message.Status.SENT


def test_staff_release_is_shown_as_the_lakio_team(
    workspace: Any, make_member: Callable[..., Any], audit_log: Any, monkeypatch: Any
) -> None:
    domain = _domain(workspace)
    monkeypatch.setattr(tasks.delete_ses_identity, "delay", lambda name: None)

    services.release_by_staff(domain, staff_user=make_member(workspace, "OWNER"))

    assert audit_log(workspace) == [
        (
            "domain.released",
            {
                "name": "mail.addispay.et",
                "status": "PENDING",
                "reason": "staff",
                "by": "lakio_team",
            },
        )
    ]


# --- Background jobs --------------------------------------------------------------------


def test_pending_check_only_asks_about_pending_domains_of_open_workspaces(
    make_workspace: Callable[..., Any], fake_ses: FakeSes
) -> None:
    open_ws = make_workspace(name="Open", sending_domain=None)
    pending = _domain(open_ws, name="a.addispay.et")
    failed = _domain(open_ws, name="b.addispay.et", status=S.FAILED)
    suspended_ws = make_workspace(name="Paused", status="SUSPENDED", sending_domain=None)
    paused = _domain(suspended_ws, name="c.addispay.et")
    fake_ses.status = "SUCCESS"

    checked = tasks.check_pending_domains()

    assert checked == 1
    statuses = {d.pk: d.status for d in Domain.objects.all()}
    assert statuses == {pending.pk: S.VERIFIED, failed.pk: S.FAILED, paused.pk: S.PENDING}


def test_pending_check_survives_ses_being_down(workspace: Any, fake_ses: FakeSes) -> None:
    _domain(workspace)
    fake_ses.down = True

    assert tasks.check_pending_domains() == 0


def test_pending_check_runs_every_ten_minutes_on_the_maintenance_queue() -> None:
    entry = django_settings.CELERY_BEAT_SCHEDULE["check-pending-domains"]
    assert entry == {"task": "mail.check_pending_domains", "schedule": 600.0}
    assert "mail.check_pending_domains" not in django_settings.CELERY_TASK_ROUTES
    assert django_settings.CELERY_TASK_DEFAULT_QUEUE == "maintenance"


def test_ses_cleanup_skips_a_name_that_was_added_again(workspace: Any, fake_ses: FakeSes) -> None:
    _domain(workspace)

    tasks.delete_ses_identity("mail.addispay.et")

    assert fake_ses.deleted == []


def test_ses_cleanup_removes_an_unused_identity(fake_ses: FakeSes) -> None:
    tasks.delete_ses_identity("mail.addispay.et")

    assert fake_ses.deleted == ["mail.addispay.et"]


# --- The send rule ----------------------------------------------------------------------


@pytest.mark.parametrize(
    ("status", "may_send"),
    [(S.VERIFIED, True), (S.DEGRADED, True), (S.PENDING, False), (S.FAILED, False)],
)
def test_only_verified_and_degraded_domains_send(
    workspace: Any, status: str, may_send: bool
) -> None:
    _domain(workspace, name="addispay.et", status=status)

    assert services.domain_may_send(workspace_id=workspace.id, domain="addispay.et") is may_send


def test_send_rule_is_exact_name_per_workspace(make_workspace: Callable[..., Any]) -> None:
    owner = make_workspace(name="Owner", sending_domain=None)
    _domain(owner, name="addispay.et", status=S.VERIFIED)
    other = make_workspace(name="Other", sending_domain=None)

    assert services.domain_may_send(workspace_id=owner.id, domain="AddisPay.ET")
    assert not services.domain_may_send(workspace_id=owner.id, domain="mail.addispay.et")
    assert not services.domain_may_send(workspace_id=other.id, domain="addispay.et")


# --- SES requests (fake Amazon) ---------------------------------------------------------


@pytest.fixture
def fake_aws(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    for name in ("AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_SESSION_TOKEN"):
        monkeypatch.setenv(name, "testing")
    with mock_aws():
        yield


@pytest.mark.usefixtures("fake_aws")
def test_ses_identity_is_created_with_2048_bit_keys_and_deleted() -> None:
    region = django_settings.AWS_SES_REGION
    client = boto3.client("sesv2", region_name=region)

    ses.create_identity("mail.addispay.et")
    ses.create_identity("mail.addispay.et")  # a leftover identity is replaced, not an error
    identity = client.get_email_identity(EmailIdentity="mail.addispay.et")
    ses.delete_identity("mail.addispay.et")
    ses.delete_identity("mail.addispay.et")  # already gone is fine

    assert identity["DkimAttributes"]["NextSigningKeyLength"] == "RSA_2048_BIT"
    listed = client.list_email_identities()["EmailIdentities"]
    assert [i["IdentityName"] for i in listed] == []
    assert ses.get_dkim_state("mail.addispay.et").status == "FAILED"


def test_local_stand_in_mode_fakes_amazon(settings: Any) -> None:
    settings.MAIL_TRANSPORT = "mailpit"

    tokens = ses.create_identity("mail.addispay.et")

    assert len(tokens) == 3 and len(set(tokens)) == 3
    assert ses.get_dkim_state("mail.addispay.et").status == "SUCCESS"
    ses.delete_identity("mail.addispay.et")
