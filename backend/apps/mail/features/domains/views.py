"""Dashboard endpoints for sending domains (docs/features/mail/domains.md)."""

from __future__ import annotations

import uuid
from collections.abc import Sequence

from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import status
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import BasePermission, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.facade import (
    HasWorkspaceRole,
    IsWorkspaceMember,
    WorkspaceRole,
    get_request_membership_role,
    get_request_workspace_context,
)
from apps.mail.features.domains import services
from apps.mail.features.domains.serializers import DomainCreateSerializer, DomainSerializer
from apps.mail.models import Domain
from core.exceptions import ErrorEnvelopeSerializer

# Who may add, verify, or try to delete (delete itself needs ADMIN/OWNER, DM-5).
_MANAGER_ROLES = (WorkspaceRole.OWNER, WorkspaceRole.ADMIN, WorkspaceRole.DEVELOPER)
_TAGS = ["Domains"]


def _error(description: str) -> OpenApiResponse:
    return OpenApiResponse(response=ErrorEnvelopeSerializer, description=description)


class _DomainView(APIView):
    """Session plane; any member reads, `DEVELOPER`+ writes; writes refused when disabled."""

    authentication_classes = (SessionAuthentication,)

    def get_permissions(self) -> Sequence[BasePermission]:
        classes: list[type[BasePermission]] = [IsAuthenticated, IsWorkspaceMember]
        if self.request.method not in ("GET", "HEAD", "OPTIONS"):
            classes.append(HasWorkspaceRole(*_MANAGER_ROLES))
        return [permission() for permission in classes]


class DomainListCreateView(_DomainView):
    @extend_schema(
        tags=_TAGS,
        summary="List domains",
        description="Lists the workspace's sending domains with their DNS records (any member).",
        responses={200: DomainSerializer(many=True), 404: _error("Not found.")},
    )
    def get(self, request: Request, workspace_id: uuid.UUID) -> Response:
        del workspace_id
        ctx = get_request_workspace_context(request)
        domains = Domain.objects.for_workspace(ctx.workspace_id).order_by("-created_at")
        return Response(DomainSerializer(domains, many=True).data)

    @extend_schema(
        tags=_TAGS,
        summary="Add domain",
        description=(
            "Adds a sending domain in `PENDING` state and returns the DNS records to add "
            "(`OWNER`/`ADMIN`/`DEVELOPER`). A name held by another workspace is "
            "`409 DOMAIN_UNAVAILABLE`."
        ),
        request=DomainCreateSerializer,
        responses={
            201: DomainSerializer,
            400: _error("Invalid name."),
            403: _error("Role not allowed, or workspace disabled."),
            404: _error("Not found."),
            409: _error("Already added here, or used by another workspace."),
            503: _error("Amazon SES unavailable."),
        },
    )
    def post(self, request: Request, workspace_id: uuid.UUID) -> Response:
        del workspace_id
        ctx = get_request_workspace_context(request)
        serializer = DomainCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        domain = services.add_domain(
            workspace_id=ctx.workspace_id,
            actor=request.user,
            name=serializer.validated_data["name"],
        )
        return Response(DomainSerializer(domain).data, status=status.HTTP_201_CREATED)


class DomainDetailView(_DomainView):
    @extend_schema(
        tags=_TAGS,
        summary="Get domain",
        responses={200: DomainSerializer, 404: _error("Not found.")},
    )
    def get(self, request: Request, workspace_id: uuid.UUID, domain_id: uuid.UUID) -> Response:
        del workspace_id
        ctx = get_request_workspace_context(request)
        domain = services.get_workspace_domain(workspace_id=ctx.workspace_id, domain_id=domain_id)
        return Response(DomainSerializer(domain).data)

    @extend_schema(
        tags=_TAGS,
        summary="Delete domain",
        description=(
            "Deletes the domain at once (`OWNER`/`ADMIN`). Sent messages are untouched; "
            "messages still queued from it fail with `DOMAIN_NOT_VERIFIED`."
        ),
        responses={
            204: OpenApiResponse(description="Domain deleted."),
            403: _error("Role not allowed, or workspace disabled."),
            404: _error("Not found."),
        },
    )
    def delete(self, request: Request, workspace_id: uuid.UUID, domain_id: uuid.UUID) -> Response:
        del workspace_id
        ctx = get_request_workspace_context(request)
        services.delete_domain(
            workspace_id=ctx.workspace_id,
            actor=request.user,
            role=get_request_membership_role(request),
            domain_id=domain_id,
        )
        return Response(status=status.HTTP_204_NO_CONTENT)


class DomainVerifyView(_DomainView):
    @extend_schema(
        tags=_TAGS,
        summary="Verify domain",
        description=(
            "Asks Amazon SES now and returns the domain's state (`OWNER`/`ADMIN`/"
            "`DEVELOPER`). At most once every 10 seconds per domain; a `FAILED` domain "
            "starts again with fresh records."
        ),
        request=None,
        responses={
            200: DomainSerializer,
            403: _error("Role not allowed, or workspace disabled."),
            404: _error("Not found."),
            409: _error("A failed domain's name is now used by another workspace."),
            429: _error("Checked too recently; see `Retry-After`."),
            503: _error("Amazon SES unavailable."),
        },
    )
    def post(self, request: Request, workspace_id: uuid.UUID, domain_id: uuid.UUID) -> Response:
        del workspace_id
        ctx = get_request_workspace_context(request)
        domain = services.verify_domain(
            workspace_id=ctx.workspace_id, actor=request.user, domain_id=domain_id
        )
        return Response(DomainSerializer(domain).data)

    def handle_exception(self, exc: Exception) -> Response:
        response: Response = super().handle_exception(exc)
        if isinstance(exc, services.VerifyTooSoonError):
            response["Retry-After"] = str(exc.details.get("retry_after", 10))
        return response
