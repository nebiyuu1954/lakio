from __future__ import annotations

import uuid

from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import status
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.features.invitations import selectors, services
from apps.accounts.features.invitations.serializers import (
    InvitationAcceptResponseSerializer,
    InvitationAcceptSerializer,
    InvitationCreateSerializer,
    WorkspaceInvitationSerializer,
)
from apps.accounts.models import User, WorkspaceMembership
from apps.accounts.permissions import (
    HasWorkspaceRole,
    IsWorkspaceMember,
    get_request_workspace_context,
)
from core.exceptions import ErrorEnvelopeSerializer


class WorkspaceInvitationListCreateView(APIView):
    """List workspace invitations or create a new tokenized invitation (OWNER/ADMIN)."""

    authentication_classes = (SessionAuthentication,)
    permission_classes = (
        IsAuthenticated,
        IsWorkspaceMember,
        HasWorkspaceRole(WorkspaceMembership.Role.OWNER, WorkspaceMembership.Role.ADMIN),
    )

    @extend_schema(
        tags=["Invitations"],
        summary="List workspace invitations",
        description="Lists workspace invitations (`OWNER`/`ADMIN`). Never exposes `token_hash`.",
        responses={
            200: WorkspaceInvitationSerializer(many=True),
            403: OpenApiResponse(response=ErrorEnvelopeSerializer, description="Forbidden."),
            404: OpenApiResponse(response=ErrorEnvelopeSerializer, description="Not found."),
        },
    )
    def get(self, request: Request, workspace_id: uuid.UUID) -> Response:
        del workspace_id
        ctx = get_request_workspace_context(request)
        invitations = selectors.list_workspace_invitations(workspace_id=ctx.workspace_id)
        return Response(
            WorkspaceInvitationSerializer(invitations, many=True).data,
            status=status.HTTP_200_OK,
        )

    @extend_schema(
        tags=["Invitations"],
        summary="Create workspace invitation",
        description=(
            "Auto-revokes expired open duplicates atomically, stores only `HMAC-SHA256` "
            "`token_hash`, logs `invitation.created`, and emails an accept link on commit."
        ),
        request=InvitationCreateSerializer,
        responses={
            201: WorkspaceInvitationSerializer,
            400: OpenApiResponse(response=ErrorEnvelopeSerializer, description="Validation error."),
            403: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="Insufficient role or workspace disabled.",
            ),
            404: OpenApiResponse(response=ErrorEnvelopeSerializer, description="Not found."),
            409: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="Active invite already open or user already a member.",
            ),
        },
    )
    def post(self, request: Request, workspace_id: uuid.UUID) -> Response:
        del workspace_id
        ctx = get_request_workspace_context(request)
        serializer = InvitationCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        assert isinstance(request.user, User)
        invitation = services.create_invitation(
            workspace_id=ctx.workspace_id,
            actor=request.user,
            email=serializer.validated_data["email"],
            role=serializer.validated_data["role"],
        )
        return Response(
            WorkspaceInvitationSerializer(invitation).data,
            status=status.HTTP_201_CREATED,
        )


class WorkspaceInvitationRevokeView(APIView):
    """Revoke an open workspace invitation (OWNER/ADMIN)."""

    authentication_classes = (SessionAuthentication,)
    permission_classes = (
        IsAuthenticated,
        IsWorkspaceMember,
        HasWorkspaceRole(WorkspaceMembership.Role.OWNER, WorkspaceMembership.Role.ADMIN),
    )

    @extend_schema(
        tags=["Invitations"],
        summary="Revoke workspace invitation",
        description=(
            "Revokes a pending invitation (`404` for foreign IDs; `409` if already accepted)."
        ),
        responses={
            200: WorkspaceInvitationSerializer,
            403: OpenApiResponse(response=ErrorEnvelopeSerializer, description="Forbidden."),
            404: OpenApiResponse(response=ErrorEnvelopeSerializer, description="Not found."),
            409: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="Invitation already accepted.",
            ),
        },
    )
    def delete(
        self,
        request: Request,
        workspace_id: uuid.UUID,
        invitation_id: uuid.UUID,
    ) -> Response:
        del workspace_id
        ctx = get_request_workspace_context(request)
        assert isinstance(request.user, User)
        invitation = services.revoke_invitation(
            workspace_id=ctx.workspace_id,
            actor=request.user,
            invitation_id=invitation_id,
        )
        return Response(
            WorkspaceInvitationSerializer(invitation).data,
            status=status.HTTP_200_OK,
        )


class InvitationAcceptView(APIView):
    """Accept an email invitation using the authenticated matching user session."""

    authentication_classes = (SessionAuthentication,)
    permission_classes = (IsAuthenticated,)

    @extend_schema(
        tags=["Invitations"],
        summary="Accept workspace invitation",
        description=(
            "Consumes a single-use token; requires verified session whose email matches "
            "`invitation.email` and an active/non-disabled workspace."
        ),
        request=InvitationAcceptSerializer,
        responses={
            200: InvitationAcceptResponseSerializer,
            400: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="Invalid, revoked, reused, or expired token.",
            ),
            403: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="Email mismatch, unverified account, or disabled workspace.",
            ),
            409: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="User is already a workspace member.",
            ),
        },
    )
    def post(self, request: Request) -> Response:
        serializer = InvitationAcceptSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        assert isinstance(request.user, User)
        invitation, workspace, membership = services.accept_invitation(
            user=request.user,
            raw_token=serializer.validated_data["token"],
        )
        return Response(
            {
                "workspace_id": workspace.id,
                "workspace_name": workspace.name,
                "role": membership.role,
                "accepted_at": invitation.accepted_at,
            },
            status=status.HTTP_200_OK,
        )
