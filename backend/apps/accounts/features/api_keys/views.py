from __future__ import annotations

import logging
import uuid
from typing import Any, cast

from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import status
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.features.api_keys import selectors, services
from apps.accounts.features.api_keys.serializers import (
    ApiKeyCreatedSerializer,
    ApiKeyCreateSerializer,
    ApiKeySerializer,
)
from apps.accounts.models import User, WorkspaceMembership
from apps.accounts.permissions import (
    HasWorkspaceRole,
    IsWorkspaceMember,
    get_request_membership_role,
    get_request_workspace_context,
)
from core.exceptions import DomainError, ErrorEnvelopeSerializer

logger = logging.getLogger(__name__)

_KEY_MANAGER_ROLES = (
    WorkspaceMembership.Role.OWNER,
    WorkspaceMembership.Role.ADMIN,
    WorkspaceMembership.Role.DEVELOPER,
)
_DENIED_AUDIT_ACTIONS = {
    "POST": "api_key.create_denied",
    "DELETE": "api_key.revoke_denied",
}
_DENIED_AUDIT_CODES = frozenset({"INSUFFICIENT_ROLE", "WORKSPACE_DISABLED", "PERMISSION_DENIED"})


def _exception_code(exc: Exception) -> str | None:
    """Return the canonical error code for domain and DRF exceptions."""
    if isinstance(exc, DomainError):
        return exc.code.upper()
    get_codes = getattr(exc, "get_codes", None)
    if callable(get_codes):
        codes = get_codes()
        if isinstance(codes, str):
            return codes.upper()
    return None


class ApiKeyDeniedAuditMixin:
    """Record denied API key management attempts without hiding the original error."""

    def handle_exception(self, exc: Exception) -> Response:
        self._record_denied_attempt(exc)
        return cast(Response, cast(Any, super()).handle_exception(exc))

    def _record_denied_attempt(self, exc: Exception) -> None:
        request = getattr(self, "request", None)
        if request is None:
            return
        action = _DENIED_AUDIT_ACTIONS.get(request.method)
        if action is None:
            return
        code = _exception_code(exc)
        if code not in _DENIED_AUDIT_CODES:
            return

        ctx = getattr(request, "workspace_ctx", None)
        workspace_id = getattr(ctx, "workspace_id", None)
        user = getattr(request, "user", None)
        if workspace_id is None or user is None or not getattr(user, "is_authenticated", False):
            return

        metadata: dict[str, Any] = {
            "reason": code,
            "during_status": getattr(ctx, "status", None),
        }
        if code == "INSUFFICIENT_ROLE":
            details = getattr(exc, "details", None)
            if isinstance(details, dict) and details.get("required_roles"):
                metadata["required_roles"] = details["required_roles"]
        if request.method == "POST":
            try:
                data = request.data
            except Exception:
                data = None
            if isinstance(data, dict):
                environment = data.get("environment")
                scopes = data.get("scopes")
                if isinstance(environment, str):
                    metadata["requested_environment"] = environment
                if isinstance(scopes, list):
                    metadata["requested_scopes"] = scopes
        else:
            key_id = getattr(self, "kwargs", {}).get("key_id")
            if key_id is not None:
                metadata["requested_key_id"] = str(key_id)

        try:
            services.record_api_key_denial(
                workspace_id=workspace_id,
                actor=user,
                action=action,
                metadata=metadata,
            )
        except Exception:
            logger.exception("Failed to record denied API key management attempt.")


class WorkspaceApiKeyListCreateView(ApiKeyDeniedAuditMixin, APIView):
    """List or mint scoped API keys inside a workspace (OWNER/ADMIN/DEVELOPER)."""

    authentication_classes = (SessionAuthentication,)
    permission_classes = (
        IsAuthenticated,
        IsWorkspaceMember,
        HasWorkspaceRole(*_KEY_MANAGER_ROLES),
    )

    @extend_schema(
        tags=["API Keys"],
        summary="List API keys",
        description=(
            "Lists workspace API key metadata (`OWNER`/`ADMIN`/`DEVELOPER`). Never exposes "
            "`key_hash` or raw secrets."
        ),
        responses={
            200: ApiKeySerializer(many=True),
            403: OpenApiResponse(response=ErrorEnvelopeSerializer, description="Forbidden."),
            404: OpenApiResponse(response=ErrorEnvelopeSerializer, description="Not found."),
        },
    )
    def get(self, request: Request, workspace_id: uuid.UUID) -> Response:
        del workspace_id
        ctx = get_request_workspace_context(request)
        keys = selectors.list_workspace_api_keys(workspace_id=ctx.workspace_id)
        return Response(
            ApiKeySerializer(keys, many=True).data,
            status=status.HTTP_200_OK,
        )

    @extend_schema(
        tags=["API Keys"],
        summary="Create API key",
        description=(
            "Mints an `lk_live_` or `lk_test_` key, stores only `HMAC-SHA256(pepper, raw_key)` "
            "with the current `pepper_version`, logs `api_key.created`, and reveals the raw "
            "`secret` exactly once. `expires_in_days` is optional; omit it or send null for a "
            "key that never expires."
        ),
        request=ApiKeyCreateSerializer,
        responses={
            201: ApiKeyCreatedSerializer,
            400: OpenApiResponse(response=ErrorEnvelopeSerializer, description="Validation error."),
            403: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="Insufficient role or workspace disabled.",
            ),
            404: OpenApiResponse(response=ErrorEnvelopeSerializer, description="Not found."),
        },
    )
    def post(self, request: Request, workspace_id: uuid.UUID) -> Response:
        del workspace_id
        ctx = get_request_workspace_context(request)
        serializer = ApiKeyCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        assert isinstance(request.user, User)
        key, raw_key = services.create_api_key(
            workspace_id=ctx.workspace_id,
            actor=request.user,
            role=get_request_membership_role(request),
            name=serializer.validated_data["name"],
            environment=serializer.validated_data["environment"],
            scopes=serializer.validated_data["scopes"],
            expires_in_days=serializer.validated_data["expires_in_days"],
        )
        return Response(
            ApiKeyCreatedSerializer(key, context={"secret": raw_key}).data,
            status=status.HTTP_201_CREATED,
        )


class WorkspaceApiKeyRevokeView(ApiKeyDeniedAuditMixin, APIView):
    """Revoke a scoped API key (idempotent, and allowed while the workspace is SUSPENDED)."""

    authentication_classes = (SessionAuthentication,)
    permission_classes = (
        IsAuthenticated,
        IsWorkspaceMember,
        HasWorkspaceRole(*_KEY_MANAGER_ROLES),
    )
    allow_when_suspended = True

    @extend_schema(
        tags=["API Keys"],
        summary="Revoke API key",
        description=(
            "Revokes a key inside its own workspace (`404` for foreign IDs; repeating is "
            "idempotent). Only `OWNER`/`ADMIN` may revoke. Still permitted while `SUSPENDED` "
            "([ADR-0011]), and blocked once `ARCHIVED`."
        ),
        responses={
            204: OpenApiResponse(description="API key revoked."),
            403: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="Insufficient role or workspace disabled.",
            ),
            404: OpenApiResponse(response=ErrorEnvelopeSerializer, description="Not found."),
        },
    )
    def delete(
        self,
        request: Request,
        workspace_id: uuid.UUID,
        key_id: uuid.UUID,
    ) -> Response:
        del workspace_id
        ctx = get_request_workspace_context(request)
        assert isinstance(request.user, User)
        services.revoke_api_key(
            workspace_id=ctx.workspace_id,
            actor=request.user,
            role=get_request_membership_role(request),
            key_id=key_id,
        )
        return Response(status=status.HTTP_204_NO_CONTENT)
