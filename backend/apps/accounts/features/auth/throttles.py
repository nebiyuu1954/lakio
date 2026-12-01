from __future__ import annotations

import hashlib

from rest_framework.request import Request
from rest_framework.throttling import SimpleRateThrottle
from rest_framework.views import APIView

from apps.accounts.models.user import UserManager


class _IPRateThrottle(SimpleRateThrottle):
    """Rate-limit requests by client IP regardless of session state."""

    def get_cache_key(self, request: Request, view: APIView) -> str | None:
        ident = self.get_ident(request)
        if not ident:
            return None
        return self.cache_format % {"scope": self.scope, "ident": ident}


class _NormalizedEmailRateThrottle(SimpleRateThrottle):
    """Rate-limit auth requests by SHA-256 hash of normalized `email` in body."""

    def get_cache_key(self, request: Request, view: APIView) -> str | None:
        raw_email = request.data.get("email") if isinstance(request.data, dict) else None
        if not isinstance(raw_email, str):
            return None
        normalized = UserManager.normalize_email(raw_email)
        if not normalized:
            return None
        digest = hashlib.sha256(normalized.encode("utf-8")).hexdigest()
        return self.cache_format % {"scope": self.scope, "ident": digest}


class RegisterIPRateThrottle(_IPRateThrottle):
    scope = "auth_register"


class LoginIPRateThrottle(_IPRateThrottle):
    scope = "auth_login_ip"


class LoginEmailRateThrottle(_NormalizedEmailRateThrottle):
    scope = "auth_login_email"


class PasswordResetIPRateThrottle(_IPRateThrottle):
    scope = "auth_password_reset_ip"


class PasswordResetEmailRateThrottle(_NormalizedEmailRateThrottle):
    scope = "auth_password_reset_email"


class PasswordResetConfirmIPRateThrottle(_IPRateThrottle):
    scope = "auth_password_reset_confirm"


class VerifyResendIPRateThrottle(_IPRateThrottle):
    scope = "auth_verify_resend_ip"


class VerifyResendEmailRateThrottle(_NormalizedEmailRateThrottle):
    scope = "auth_verify_resend_email"
