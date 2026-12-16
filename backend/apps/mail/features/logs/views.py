"""Dashboard endpoints for the Logs page (docs/features/mail/logs.md). Read-only."""

from __future__ import annotations

import uuid
from typing import Any

from django.db.models import QuerySet
from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema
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
from apps.mail.features.logs import selectors
from apps.mail.features.logs.serializers import EmailDetailSerializer, EmailListItemSerializer
from apps.mail.models import Message
from core.exceptions import ErrorEnvelopeSerializer
from core.pagination import StandardPageNumberPagination

# Role table: "See delivery logs"; ACCOUNTANT never sees recipients (docs/architecture/tenancy.md).
_ROLES = (
    WorkspaceRole.OWNER,
    WorkspaceRole.ADMIN,
    WorkspaceRole.DEVELOPER,
    WorkspaceRole.VIEWER,
)
# Email bodies hold login codes and reset links: VIEWER sees the timeline, not the body.
CONTENT_ROLES = frozenset({WorkspaceRole.OWNER, WorkspaceRole.ADMIN, WorkspaceRole.DEVELOPER})
_TAGS = ["Logs"]
_PERMISSIONS = (IsAuthenticated, IsWorkspaceMember, HasWorkspaceRole(*_ROLES))


def _error(description: str) -> OpenApiResponse:
    return OpenApiResponse(response=ErrorEnvelopeSerializer, description=description)


class MessageListView(ListAPIView[Message]):
    """List the workspace's emails (`OWNER`/`ADMIN`/`DEVELOPER`/`VIEWER`)."""

    authentication_classes = (SessionAuthentication,)
    permission_classes = _PERMISSIONS
    serializer_class = EmailListItemSerializer
    pagination_class = StandardPageNumberPagination
    filter_backends = ()

    def get_queryset(self) -> QuerySet[Message]:
        ctx = get_request_workspace_context(self.request)
        status = (self.request.query_params.get("status") or "").strip() or None
        if status is not None and status not in Message.Status.values:
            raise ValidationError(
                {"status": [f"Choose one of: {', '.join(Message.Status.values)}."]}
            )
        return selectors.list_messages(
            workspace_id=ctx.workspace_id,
            search=self.request.query_params.get("search"),
            status=status,
        )

    @extend_schema(
        tags=_TAGS,
        summary="List emails",
        description=(
            "The workspace's emails, newest first (`OWNER`/`ADMIN`/`DEVELOPER`/`VIEWER`). "
            "`search` matches part of a recipient address or the subject."
        ),
        parameters=[
            OpenApiParameter(
                name="search",
                type=str,
                required=False,
                description="Part of a recipient address or the subject.",
            ),
            OpenApiParameter(
                name="status", type=str, required=False, enum=list(Message.Status.values)
            ),
        ],
        responses={
            200: EmailListItemSerializer(many=True),
            400: _error("Unknown status."),
            403: _error("Role not allowed."),
            404: _error("Not found."),
        },
    )
    def get(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        return super().get(request, *args, **kwargs)


class MessageDetailView(APIView):
    """One email and its timeline; the body only for `OWNER`/`ADMIN`/`DEVELOPER`."""

    authentication_classes = (SessionAuthentication,)
    permission_classes = _PERMISSIONS

    @extend_schema(
        tags=_TAGS,
        summary="Get email",
        description=(
            "One email with its delivery timeline. `html` and `text` are null and "
            "`content_visible` is false for `VIEWER`, because bodies hold login codes."
        ),
        responses={
            200: EmailDetailSerializer,
            403: _error("Role not allowed."),
            404: _error("Not found."),
        },
    )
    def get(self, request: Request, workspace_id: uuid.UUID, message_id: uuid.UUID) -> Response:
        del workspace_id
        ctx = get_request_workspace_context(request)
        message = selectors.get_message(workspace_id=ctx.workspace_id, message_id=message_id)
        serializer = EmailDetailSerializer(
            message, context={"content_visible": ctx.role in CONTENT_ROLES}
        )
        return Response(serializer.data)
