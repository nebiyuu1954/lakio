from __future__ import annotations

from datetime import datetime, timedelta

from django.db.models import Q
from django.utils import timezone
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.request import Request

from apps.accounts.models import ApiKey
from core.crypto import get_active_peppers, hmac_sha256_hex

BEARER_SCHEME = "Bearer"
KEY_PREFIXES = ("lk_live_", "lk_test_")
LAST_USED_REFRESH_INTERVAL = timedelta(minutes=5)
INVALID_API_KEY_MESSAGE = "Invalid API key."


class ApiKeyAuthentication(BaseAuthentication):
    """Authenticate `Bearer lk_live_...` / `lk_test_...` keys via direct `key_hash` lookup."""

    def authenticate(self, request: Request) -> tuple[None, ApiKey] | None:
        """Resolve a live or sandbox key onto `request.auth`, or raise a canonical `401`."""
        header = request.headers.get("Authorization")
        if not header:
            return None

        scheme, _, candidate = header.partition(" ")
        if scheme.lower() != BEARER_SCHEME.lower():
            return None
        secret = candidate.strip()
        if not secret:
            return None
        if not secret.startswith(KEY_PREFIXES):
            raise AuthenticationFailed(
                INVALID_API_KEY_MESSAGE,
                code="INVALID_API_KEY",
            )

        now = timezone.now()
        key: ApiKey | None = None
        for pepper in get_active_peppers().values():
            key = (
                ApiKey.objects.select_related("workspace")
                .filter(key_hash=hmac_sha256_hex(secret, pepper))
                .first()
            )
            if key is not None:
                break
        if key is None or not key.is_active(at=now):
            raise AuthenticationFailed(
                INVALID_API_KEY_MESSAGE,
                code="INVALID_API_KEY",
            )

        self._refresh_last_used_at(key=key, now=now)
        return None, key

    def authenticate_header(self, request: Request) -> str:
        """Return the `WWW-Authenticate` challenge so failures stay `401`, not `403`."""
        del request
        return f'{BEARER_SCHEME} realm="Lakio"'

    @staticmethod
    def _refresh_last_used_at(*, key: ApiKey, now: datetime) -> None:
        """Refresh `last_used_at` at most once per 5 minutes to avoid hot-path writes."""
        cutoff = now - LAST_USED_REFRESH_INTERVAL
        ApiKey.objects.filter(pk=key.pk).filter(
            Q(last_used_at__isnull=True) | Q(last_used_at__lt=cutoff)
        ).update(last_used_at=now)
