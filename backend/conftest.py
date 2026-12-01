"""Shared root pytest fixtures for all Lakio backend test suites (`tests/` and `apps/`)."""

from __future__ import annotations

from collections.abc import Iterator

import pytest
from django.core.cache import cache


@pytest.fixture(autouse=True)
def _clear_cache_between_tests() -> Iterator[None]:
    """Reset cache/throttle counters between tests so rate-limit state never leaks."""
    cache.clear()
    yield
    cache.clear()
