"""Shared root pytest fixtures for all Lakio backend test suites (`tests/` and `apps/`)."""

from __future__ import annotations

import secrets
from collections.abc import Callable, Iterator
from typing import Any

import pytest
from django.core.cache import cache

from apps.accounts.models import ApiKey, Workspace
from core.crypto import get_current_pepper, hmac_sha256_hex


@pytest.fixture(autouse=True)
def _clear_cache_between_tests() -> Iterator[None]:
    """Reset cache/throttle counters between tests so rate-limit state never leaks."""
    cache.clear()
    yield
    cache.clear()


@pytest.fixture
def make_workspace(db: None) -> Callable[..., Workspace]:
    """Create a workspace; `status` takes the stored value such as "ACTIVE".

    Lets app test suites (for example `apps/mail/tests`) build tenants without
    importing `accounts` models, which import-linter forbids outside the facade.
    """

    def _make(name: str = "Test Workspace", status: str = "ACTIVE") -> Workspace:
        return Workspace.objects.create(name=name, status=status)

    return _make


@pytest.fixture
def make_api_key(db: None) -> Callable[..., tuple[str, ApiKey]]:
    """Create an API key for a workspace and return `(raw_secret, key)`."""

    def _make(
        workspace: Workspace,
        environment: str = "LIVE",
        scopes: list[str] | None = None,
        **extra: Any,
    ) -> tuple[str, ApiKey]:
        prefix = "lk_test_" if environment == "TEST" else "lk_live_"
        raw = f"{prefix}{secrets.token_hex(16)}"
        pepper_version, pepper = get_current_pepper()
        key = ApiKey.objects.create(
            workspace=workspace,
            name="Fixture Key",
            environment=environment,
            pepper_version=pepper_version,
            prefix=raw[:16],
            key_hash=hmac_sha256_hex(raw, pepper),
            scopes=scopes if scopes is not None else ["sending_access"],
            **extra,
        )
        return raw, key

    return _make
