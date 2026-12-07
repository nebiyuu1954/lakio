"""The `/v1` API key plane for mail endpoints (two auth planes, ADR-0002 and ADR-0013)."""

from __future__ import annotations

from typing import Any

from drf_spectacular.extensions import OpenApiAuthenticationExtension
from rest_framework.authentication import BaseAuthentication
from rest_framework.permissions import BasePermission
from rest_framework.request import Request
from rest_framework.views import APIView

from apps.accounts.facade import ApiKeyPrincipalDTO, authenticate_api_key

BEARER_REALM = 'Bearer realm="Lakio"'


class V1ApiKeyAuthentication(BaseAuthentication):
    """Attach the caller's `ApiKeyPrincipalDTO` to `request.auth`; sessions are never read."""

    def authenticate(self, request: Request) -> tuple[None, ApiKeyPrincipalDTO] | None:
        principal = authenticate_api_key(request)
        if principal is None:
            return None
        return None, principal

    def authenticate_header(self, request: Request) -> str:
        """Return the challenge so a missing key is `401`, not `403`."""
        del request
        return BEARER_REALM


class V1ApiKeyScheme(OpenApiAuthenticationExtension):  # type: ignore[no-untyped-call]
    """Describe the `/v1` key plane in the OpenAPI schema as HTTP bearer auth."""

    target_class = "apps.mail.features.sending.authentication.V1ApiKeyAuthentication"
    name = "ApiKeyAuth"

    def get_security_definition(self, auto_schema: Any) -> dict[str, str]:
        del auto_schema
        return {
            "type": "http",
            "scheme": "bearer",
            "description": "An `lk_live_...` API key: `Authorization: Bearer lk_live_...`.",
        }


class HasApiKey(BasePermission):
    """Allow only requests that presented a valid API key."""

    def has_permission(self, request: Request, view: APIView) -> bool:
        del view
        return isinstance(request.auth, ApiKeyPrincipalDTO)


def get_principal(request: Request) -> ApiKeyPrincipalDTO:
    """Return the principal attached by `V1ApiKeyAuthentication`."""
    principal = request.auth
    if not isinstance(principal, ApiKeyPrincipalDTO):
        raise RuntimeError("API key principal was not attached to the request.")
    return principal
