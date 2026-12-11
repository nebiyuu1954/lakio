from __future__ import annotations

from django.db.models import QuerySet
from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema
from rest_framework.authentication import SessionAuthentication
from rest_framework.exceptions import ValidationError
from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated

from apps.accounts.features.audit import selectors
from apps.accounts.features.audit.selectors import AUDIT_CATEGORIES
from apps.accounts.features.audit.serializers import AuditEventSerializer
from apps.accounts.models import AuditEvent, WorkspaceMembership
from apps.accounts.permissions import (
    HasWorkspaceRole,
    IsWorkspaceMember,
    get_request_workspace_context,
)
from core.exceptions import ErrorEnvelopeSerializer
from core.pagination import StandardPageNumberPagination


@extend_schema(
    tags=["Audit"],
    summary="List workspace audit events",
    description="Paginated immutable audit trail restricted to workspace `OWNER` and `ADMIN`.",
    parameters=[
        OpenApiParameter(name="action", type=str, required=False),
        OpenApiParameter(name="target_type", type=str, required=False),
        OpenApiParameter(
            name="category",
            type=str,
            required=False,
            enum=sorted(AUDIT_CATEGORIES),
            description=(
                "Readable group: team, api_keys, invitations, domains, suppressions, or workspace."
            ),
        ),
    ],
    responses={
        200: AuditEventSerializer(many=True),
        403: OpenApiResponse(
            response=ErrorEnvelopeSerializer,
            description="Insufficient permissions (`OWNER` or `ADMIN` required).",
        ),
        404: OpenApiResponse(
            response=ErrorEnvelopeSerializer,
            description="Workspace not found or caller is not a member.",
        ),
    },
)
class AuditEventListView(ListAPIView[AuditEvent]):
    """Paginated read-only audit trail restricted to workspace OWNER and ADMIN."""

    authentication_classes = (SessionAuthentication,)
    permission_classes = (
        IsAuthenticated,
        IsWorkspaceMember,
        HasWorkspaceRole(WorkspaceMembership.Role.OWNER, WorkspaceMembership.Role.ADMIN),
    )
    serializer_class = AuditEventSerializer
    pagination_class = StandardPageNumberPagination
    filter_backends = ()

    def get_queryset(self) -> QuerySet[AuditEvent]:
        ctx = get_request_workspace_context(self.request)
        action = self.request.query_params.get("action")
        target_type = self.request.query_params.get("target_type")
        category = (self.request.query_params.get("category") or "").strip() or None
        if category is not None and category not in AUDIT_CATEGORIES:
            raise ValidationError(
                {"category": [f"Choose one of: {', '.join(sorted(AUDIT_CATEGORIES))}."]}
            )
        return selectors.list_workspace_audit_events(
            workspace_id=ctx.workspace_id,
            action=action.strip() if action else None,
            target_type=target_type.strip() if target_type else None,
            category=category,
        )
