from __future__ import annotations

import hashlib
import hmac

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured


def hmac_sha256_hex(secret: str, pepper: bytes) -> str:
    """Compute a 64-character lowercase HMAC-SHA256 hex digest using a server pepper."""
    if not pepper:
        raise ImproperlyConfigured("Server pepper must not be empty.")
    return hmac.new(pepper, secret.encode("utf-8"), hashlib.sha256).hexdigest()


def get_current_pepper() -> tuple[int, bytes]:
    """Return `(CURRENT_PEPPER_VERSION, pepper_bytes)` configured for new secrets."""
    version = int(settings.CURRENT_PEPPER_VERSION)
    peppers: dict[int, bytes] = settings.SERVER_PEPPERS
    pepper = peppers.get(version, b"")
    if not pepper:
        raise ImproperlyConfigured(
            f"SERVER_PEPPER_V{version} is missing or empty for CURRENT_PEPPER_VERSION={version}."
        )
    return version, pepper


def get_active_peppers() -> dict[int, bytes]:
    """Return all configured non-empty peppers keyed by integer version (current first)."""
    current_version, current_pepper = get_current_pepper()
    ordered: dict[int, bytes] = {current_version: current_pepper}
    for version, pepper in sorted(settings.SERVER_PEPPERS.items(), reverse=True):
        if version != current_version and pepper:
            ordered[version] = pepper
    return ordered
