from __future__ import annotations

import pytest
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured

from config.settings.base import read_mail_transport


def test_tests_use_the_fake_ses_transport() -> None:
    """Tests send through the SES transport, which moto fakes; never Mailpit or real AWS."""
    assert settings.MAIL_TRANSPORT == "ses"


def test_celery_hands_back_jobs_from_crashed_workers() -> None:
    """A worker that dies mid-task returns the job to the queue (ADR-0006 crash safety)."""
    assert settings.CELERY_TASK_ACKS_LATE is True
    assert settings.CELERY_TASK_REJECT_ON_WORKER_LOST is True


@pytest.mark.parametrize("value", ["ses", "mailpit"])
def test_known_transports_are_accepted(monkeypatch: pytest.MonkeyPatch, value: str) -> None:
    monkeypatch.setenv("MAIL_TRANSPORT", value)
    assert read_mail_transport(default="ses") == value


def test_unknown_transport_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    """A typo such as 'mailpit ' or 'smtp' stops Django from starting instead of sending nowhere."""
    monkeypatch.setenv("MAIL_TRANSPORT", "smtp")
    with pytest.raises(ImproperlyConfigured):
        read_mail_transport(default="ses")
