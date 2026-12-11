"""Dashboard endpoints for the suppression list (docs/features/mail/suppressions.md)."""

from __future__ import annotations

import uuid
from typing import Any

from django.db.models import QuerySet
from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema
from rest_framework import status
from rest_framework.authentication import SessionAuthentication
from rest_framework.exceptions import ValidationError
from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.facade import (
    HasWorkspaceRole,
    IsWorkspaceMember,
    WorkspaceRole,
    get_request_workspace_context,
)
from apps.mail.features.suppressions import services
from apps.mail.features.suppressions.serializers import (
    SuppressionCreateSerializer,
    SuppressionSerializer,
)
from apps.mail.models import Suppression
from core.exceptions import ErrorEnvelopeSerializer
from core.pagination import StandardPageNumberPagination

# Role table: "See and override suppressions" (docs/architecture/tenancy.md).
_ROLES = (WorkspaceRole.OWNER, WorkspaceRole.ADMIN, WorkspaceRole.DEVELOPER)
_TAGS = ["Suppressions"]
_PERMISSIONS = (IsAuthenticated, IsWorkspaceMember, HasWorkspaceRole(*_ROLES))


def _error(description: str) -> OpenApiResponse:
    return OpenApiResponse(response=ErrorEnvelopeSerializer, description=description)


class SuppressionListCreateView(ListAPIView[Suppression]):
    """List and add suppressions (`OWNER`/`ADMIN`/`DEVELOPER`)."""

    authentication_classes = (SessionAuthentication,)
    permission_classes = _PERMISSIONS
    serializer_class = SuppressionSerializer
    pagination_class = StandardPageNumberPagination
    filter_backends = ()

    def get_queryset(self) -> QuerySet[Suppression]:
        ctx = get_request_workspace_context(self.request)
        reason = (self.request.query_params.get("reason") or "").strip() or None
        if reason is not None and reason not in Suppression.Reason.values:
            raise ValidationError(
                {"reason": [f"Choose one of: {', '.join(Suppression.Reason.values)}."]}
            )
        return services.list_suppressions(
            workspace_id=ctx.workspace_id,
            search=self.request.query_params.get("search"),
            reason=reason,
        )

    @extend_schema(
        tags=_TAGS,
        summary="List suppressions",
        description=(
            "Addresses this workspace will not email, newest first, with why "
            "(`OWNER`/`ADMIN`/`DEVELOPER`)."
        ),
        parameters=[
            OpenApiParameter(
                name="search", type=str, required=False, description="Part of an address."
            ),
            OpenApiParameter(
                name="reason", type=str, required=False, enum=list(Suppression.Reason.values)
            ),
        ],
        responses={
            200: SuppressionSerializer(many=True),
            403: _error("Role not allowed."),
            404: _error("Not found."),
        },
    )
    def get(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        return super().get(request, *args, **kwargs)

    @extend_schema(
        tags=_TAGS,
        summary="Add suppression",
        description="Blocks an address by hand (`OWNER`/`ADMIN`/`DEVELOPER`).",
        request=SuppressionCreateSerializer,
        responses={
            201: SuppressionSerializer,
            400: _error("Invalid address."),
            403: _error("Role not allowed, or workspace disabled."),
            404: _error("Not found."),
            409: _error("`ALREADY_SUPPRESSED`."),
        },
    )
    def post(self, request: Request, workspace_id: uuid.UUID) -> Response:
        del workspace_id
        ctx = get_request_workspace_context(request)
        serializer = SuppressionCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        suppression = services.add_manual(
            workspace_id=ctx.workspace_id,
            actor=request.user,
            email=serializer.validated_data["email"],
            note=serializer.validated_data["note"],
        )
        return Response(SuppressionSerializer(suppression).data, status=status.HTTP_201_CREATED)


class SuppressionDetailView(APIView):
    """Clear one suppression (`OWNER`/`ADMIN`/`DEVELOPER`); never a complaint."""

    authentication_classes = (SessionAuthentication,)
    permission_classes = _PERMISSIONS

    @extend_schema(
        tags=_TAGS,
        summary="Clear suppression",
        description=(
            "Removes an accidental bounce or a manual block, so the address can be "
            "emailed again. A complaint is `409 COMPLAINT_CANNOT_BE_CLEARED`."
        ),
        responses={
            204: OpenApiResponse(description="Cleared."),
            403: _error("Role not allowed, or workspace disabled."),
            404: _error("Not found."),
            409: _error("`COMPLAINT_CANNOT_BE_CLEARED`."),
        },
    )
    def delete(
        self, request: Request, workspace_id: uuid.UUID, suppression_id: uuid.UUID
    ) -> Response:
        del workspace_id
        ctx = get_request_workspace_context(request)
        services.clear(
            workspace_id=ctx.workspace_id, actor=request.user, suppression_id=suppression_id
        )
        return Response(status=status.HTTP_204_NO_CONTENT)
