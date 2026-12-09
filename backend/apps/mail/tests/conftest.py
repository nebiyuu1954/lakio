"""Shared fixtures for the mail app's tests."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import pytest

from apps.mail.models import Domain

SENDER_DOMAIN = "addispay.et"


@pytest.fixture
def make_workspace(make_workspace: Callable[..., Any]) -> Callable[..., Any]:
    """Wrap the root fixture: the first workspace of a test owns `addispay.et`, verified.

    Send tests use `otp@addispay.et`, so they exercise the real domain rule. A name is
    held by one workspace only (ADR-0018), so later workspaces in the same test get no
    domain unless they ask for another name. Pass `sending_domain=None` for no domain,
    or `domain_status` to pick a different state.
    """

    def _make(
        *args: Any,
        sending_domain: str | None = SENDER_DOMAIN,
        domain_status: str = Domain.Status.VERIFIED,
        **kwargs: Any,
    ) -> Any:
        workspace = make_workspace(*args, **kwargs)
        taken = Domain.objects.filter(
            name=sending_domain, status__in=Domain.HOLDING_STATUSES
        ).exists()
        if sending_domain is not None and not taken:
            Domain.objects.create(
                workspace=workspace,
                name=sending_domain,
                status=domain_status,
                dkim_tokens=["token1", "token2", "token3"],
            )
        return workspace

    return _make
