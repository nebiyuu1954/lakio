from __future__ import annotations

import uuid
from typing import Any

from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import status
from rest_framework.authentication import SessionAuthentication
from rest_framework.exceptions import NotFound
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.features.workspaces import selectors, services
from apps.accounts.features.workspaces.serializers import (
    MemberCreatedKeySerializer,
    MemberRemoveResponseSerializer,
    MemberRemoveSerializer,
    MemberRoleUpdateSerializer,
    TransferOwnershipResponseSerializer,
    TransferOwnershipSerializer,
    WorkspaceArchiveResponseSerializer,
    WorkspaceCreateSerializer,
    WorkspaceMemberSerializer,
    WorkspaceSerializer,
    WorkspaceUpdateSerializer,
)
from apps.accounts.models import User, WorkspaceMembership
from apps.accounts.permissions import (
    HasWorkspaceRole,
    IsWorkspaceMember,
    get_request_workspace_context,
)
from core.exceptions import ErrorEnvelopeSerializer


class WorkspaceListCreateView(APIView):
    """List the caller's workspaces or create a new SANDBOX workspace."""

    authentication_classes = (SessionAuthentication,)
    permission_classes = (IsAuthenticated,)

    @extend_schema(
        tags=["Workspaces"],
        summary="List my workspaces",
        responses={
            200: WorkspaceSerializer(many=True),
            403: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="Authentication credentials missing or invalid.",
            ),
        },
    )
    def get(self, request: Request) -> Response:
        assert isinstance(request.user, User)
        summaries = selectors.list_user_workspaces(user_id=request.user.id)
        return Response(WorkspaceSerializer(summaries, many=True).data, status=status.HTTP_200_OK)

    @extend_schema(
        tags=["Workspaces"],
        summary="Create workspace",
        description=(
            "Creates a `SANDBOX` workspace + `OWNER` membership atomically. Blocked (`403`) if "
            "caller holds any `SUSPENDED` workspace membership."
        ),
        request=WorkspaceCreateSerializer,
        responses={
            201: WorkspaceSerializer,
            400: OpenApiResponse(response=ErrorEnvelopeSerializer, description="Validation error."),
            403: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="Blocked by existing SUSPENDED workspace or CSRF failure.",
            ),
        },
    )
    def post(self, request: Request) -> Response:
        serializer = WorkspaceCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        assert isinstance(request.user, User)
        workspace = services.create_workspace(
            user=request.user,
            name=serializer.validated_data["name"],
            billing_email=serializer.validated_data.get("billing_email"),
        )
        summary = selectors.get_workspace_summary(
            workspace_id=workspace.id,
            role=WorkspaceMembership.Role.OWNER,
        )
        return Response(WorkspaceSerializer(summary).data, status=status.HTTP_201_CREATED)


class WorkspaceDetailView(APIView):
    """Retrieve workspace settings (any member) or update them (OWNER/ADMIN)."""

    authentication_classes = (SessionAuthentication,)

    def get_permissions(self) -> list[Any]:
        if self.request.method == "PATCH":
            role_perm = HasWorkspaceRole(
                WorkspaceMembership.Role.OWNER,
                WorkspaceMembership.Role.ADMIN,
            )
            return [IsAuthenticated(), IsWorkspaceMember(), role_perm()]
        return [IsAuthenticated(), IsWorkspaceMember()]

    @extend_schema(
        tags=["Workspaces"],
        summary="Get workspace settings",
        responses={
            200: WorkspaceSerializer,
            404: OpenApiResponse(response=ErrorEnvelopeSerializer, description="Not found."),
        },
    )
    def get(self, request: Request, workspace_id: uuid.UUID) -> Response:
        del workspace_id
        ctx = get_request_workspace_context(request)
        assert ctx.role is not None
        summary = selectors.get_workspace_summary(workspace_id=ctx.workspace_id, role=ctx.role)
        return Response(WorkspaceSerializer(summary).data, status=status.HTTP_200_OK)

    @extend_schema(
        tags=["Workspaces"],
        summary="Update workspace settings",
        description="Updates `name` and/or `billing_email` (`OWNER`/`ADMIN` only).",
        request=WorkspaceUpdateSerializer,
        responses={
            200: WorkspaceSerializer,
            400: OpenApiResponse(response=ErrorEnvelopeSerializer, description="Validation error."),
            403: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="Insufficient role or workspace disabled.",
            ),
            404: OpenApiResponse(response=ErrorEnvelopeSerializer, description="Not found."),
        },
    )
    def patch(self, request: Request, workspace_id: uuid.UUID) -> Response:
        del workspace_id
        ctx = get_request_workspace_context(request)
        serializer = WorkspaceUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        assert isinstance(request.user, User)

        kwargs: dict[str, Any] = {}
        if "name" in serializer.validated_data:
            kwargs["name"] = serializer.validated_data["name"]
        if "billing_email" in serializer.validated_data:
            kwargs["billing_email"] = serializer.validated_data["billing_email"]

        services.update_workspace(
            workspace_id=ctx.workspace_id,
            actor=request.user,
            **kwargs,
        )
        assert ctx.role is not None
        summary = selectors.get_workspace_summary(workspace_id=ctx.workspace_id, role=ctx.role)
        return Response(WorkspaceSerializer(summary).data, status=status.HTTP_200_OK)


class WorkspaceSubmitReviewView(APIView):
    """Transition a SANDBOX workspace to PENDING_REVIEW."""

    authentication_classes = (SessionAuthentication,)
    permission_classes = (
        IsAuthenticated,
        IsWorkspaceMember,
        HasWorkspaceRole(WorkspaceMembership.Role.OWNER, WorkspaceMembership.Role.ADMIN),
    )

    @extend_schema(
        tags=["Workspaces"],
        summary="Submit workspace for review",
        description="Moves workspace from `SANDBOX` to `PENDING_REVIEW` (`OWNER`/`ADMIN`).",
        request=None,
        responses={
            200: WorkspaceSerializer,
            403: OpenApiResponse(response=ErrorEnvelopeSerializer, description="Forbidden."),
            404: OpenApiResponse(response=ErrorEnvelopeSerializer, description="Not found."),
            409: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="Workspace is not in SANDBOX status.",
            ),
        },
    )
    def post(self, request: Request, workspace_id: uuid.UUID) -> Response:
        del workspace_id
        ctx = get_request_workspace_context(request)
        assert isinstance(request.user, User)
        services.submit_workspace_for_review(workspace_id=ctx.workspace_id, actor=request.user)
        assert ctx.role is not None
        summary = selectors.get_workspace_summary(workspace_id=ctx.workspace_id, role=ctx.role)
        return Response(WorkspaceSerializer(summary).data, status=status.HTTP_200_OK)


class WorkspaceArchiveView(APIView):
    """Archive a workspace (OWNER only), revoking all active API keys and open invites."""

    authentication_classes = (SessionAuthentication,)
    permission_classes = (
        IsAuthenticated,
        IsWorkspaceMember,
        HasWorkspaceRole(WorkspaceMembership.Role.OWNER),
    )

    @extend_schema(
        tags=["Workspaces"],
        summary="Archive workspace",
        description=(
            "Terminal soft-close (`OWNER` only): sets `status=ARCHIVED`, revokes active API keys "
            "and open invitations atomically, and retains `AuditEvent` records."
        ),
        request=None,
        responses={
            200: WorkspaceArchiveResponseSerializer,
            403: OpenApiResponse(response=ErrorEnvelopeSerializer, description="Forbidden."),
            404: OpenApiResponse(response=ErrorEnvelopeSerializer, description="Not found."),
        },
    )
    def post(self, request: Request, workspace_id: uuid.UUID) -> Response:
        del workspace_id
        ctx = get_request_workspace_context(request)
        assert isinstance(request.user, User)
        workspace, revoked_keys, revoked_invites = services.archive_workspace(
            workspace_id=ctx.workspace_id,
            actor=request.user,
        )
        return Response(
            {
                "id": workspace.id,
                "status": workspace.status,
                "revoked_api_keys_count": revoked_keys,
                "revoked_invitations_count": revoked_invites,
            },
            status=status.HTTP_200_OK,
        )


class WorkspaceTransferOwnershipView(APIView):
    """Transfer workspace OWNER role to an existing member (OWNER only)."""

    authentication_classes = (SessionAuthentication,)
    permission_classes = (
        IsAuthenticated,
        IsWorkspaceMember,
        HasWorkspaceRole(WorkspaceMembership.Role.OWNER),
    )

    @extend_schema(
        tags=["Workspaces"],
        summary="Transfer workspace ownership",
        description=(
            "Atomically demotes current `OWNER` to `ADMIN` and promotes target member "
            "(`OWNER` only)."
        ),
        request=TransferOwnershipSerializer,
        responses={
            200: TransferOwnershipResponseSerializer,
            400: OpenApiResponse(
                response=ErrorEnvelopeSerializer, description="Invalid transfer target."
            ),
            403: OpenApiResponse(response=ErrorEnvelopeSerializer, description="Forbidden."),
            404: OpenApiResponse(response=ErrorEnvelopeSerializer, description="Not found."),
        },
    )
    def post(self, request: Request, workspace_id: uuid.UUID) -> Response:
        del workspace_id
        ctx = get_request_workspace_context(request)
        serializer = TransferOwnershipSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        assert isinstance(request.user, User)
        previous_owner, new_owner = services.transfer_workspace_ownership(
            workspace_id=ctx.workspace_id,
            actor=request.user,
            target_member_id=serializer.validated_data["target_member_id"],
        )
        return Response(
            {
                "workspace_id": ctx.workspace_id,
                "new_owner_member_id": new_owner.id,
                "previous_owner_role": previous_owner.role,
            },
            status=status.HTTP_200_OK,
        )


class WorkspaceMemberListView(APIView):
    """List workspace members (OWNER/ADMIN)."""

    authentication_classes = (SessionAuthentication,)
    permission_classes = (
        IsAuthenticated,
        IsWorkspaceMember,
        HasWorkspaceRole(WorkspaceMembership.Role.OWNER, WorkspaceMembership.Role.ADMIN),
    )

    @extend_schema(
        tags=["Workspaces"],
        summary="List workspace members",
        responses={
            200: WorkspaceMemberSerializer(many=True),
            403: OpenApiResponse(response=ErrorEnvelopeSerializer, description="Forbidden."),
            404: OpenApiResponse(response=ErrorEnvelopeSerializer, description="Not found."),
        },
    )
    def get(self, request: Request, workspace_id: uuid.UUID) -> Response:
        del workspace_id
        ctx = get_request_workspace_context(request)
        members = selectors.list_workspace_members(workspace_id=ctx.workspace_id)
        return Response(
            WorkspaceMemberSerializer(members, many=True).data,
            status=status.HTTP_200_OK,
        )


class WorkspaceMemberDetailView(APIView):
    """Update a member's role or remove a member (with optional key revocation)."""

    authentication_classes = (SessionAuthentication,)
    permission_classes = (
        IsAuthenticated,
        IsWorkspaceMember,
        HasWorkspaceRole(WorkspaceMembership.Role.OWNER, WorkspaceMembership.Role.ADMIN),
    )
    allow_when_suspended = True

    def initial(self, request: Request, *args: Any, **kwargs: Any) -> None:
        # Only DELETE member removal is allowlisted during SUSPENDED state per ADR-0011.
        self.allow_when_suspended = request.method == "DELETE"
        super().initial(request, *args, **kwargs)

    @extend_schema(
        tags=["Workspaces"],
        summary="Update member role",
        description="Updates a non-`OWNER` member's RBAC role (`OWNER`/`ADMIN` only).",
        request=MemberRoleUpdateSerializer,
        responses={
            200: WorkspaceMemberSerializer,
            400: OpenApiResponse(response=ErrorEnvelopeSerializer, description="Validation error."),
            403: OpenApiResponse(response=ErrorEnvelopeSerializer, description="Forbidden."),
            404: OpenApiResponse(response=ErrorEnvelopeSerializer, description="Not found."),
            409: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="Cannot change OWNER role directly.",
            ),
        },
    )
    def patch(
        self,
        request: Request,
        workspace_id: uuid.UUID,
        member_id: uuid.UUID,
    ) -> Response:
        del workspace_id
        ctx = get_request_workspace_context(request)
        serializer = MemberRoleUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        assert isinstance(request.user, User)
        member = services.update_member_role(
            workspace_id=ctx.workspace_id,
            actor=request.user,
            member_id=member_id,
            new_role=serializer.validated_data["role"],
        )
        return Response(WorkspaceMemberSerializer(member).data, status=status.HTTP_200_OK)

    @extend_schema(
        tags=["Workspaces"],
        summary="Remove workspace member",
        description=(
            "Removes a non-`OWNER` member (permitted while `SUSPENDED` per ADR-0011, blocked when "
            "`ARCHIVED`) and optionally revokes creator-linked `ApiKey`s atomically."
        ),
        request=MemberRemoveSerializer,
        responses={
            200: MemberRemoveResponseSerializer,
            403: OpenApiResponse(response=ErrorEnvelopeSerializer, description="Forbidden."),
            404: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="Member or requested key ID not found in workspace.",
            ),
            409: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="Cannot remove workspace OWNER directly.",
            ),
        },
    )
    def delete(
        self,
        request: Request,
        workspace_id: uuid.UUID,
        member_id: uuid.UUID,
    ) -> Response:
        del workspace_id
        ctx = get_request_workspace_context(request)
        serializer = MemberRemoveSerializer(data=request.data or {})
        serializer.is_valid(raise_exception=True)
        assert isinstance(request.user, User)
        removed_id, revoked_key_ids = services.remove_workspace_member(
            workspace_id=ctx.workspace_id,
            actor=request.user,
            member_id=member_id,
            revoke_key_ids=serializer.validated_data.get("revoke_key_ids"),
        )
        return Response(
            {
                "removed_member_id": removed_id,
                "revoked_key_ids": revoked_key_ids,
            },
            status=status.HTTP_200_OK,
        )


class WorkspaceMemberCreatedKeysView(APIView):
    """Inspect active API keys created by a member before removing them (ADR-0011)."""

    authentication_classes = (SessionAuthentication,)
    permission_classes = (
        IsAuthenticated,
        IsWorkspaceMember,
        HasWorkspaceRole(WorkspaceMembership.Role.OWNER, WorkspaceMembership.Role.ADMIN),
    )

    @extend_schema(
        tags=["Workspaces"],
        summary="List active API keys created by member",
        responses={
            200: MemberCreatedKeySerializer(many=True),
            403: OpenApiResponse(response=ErrorEnvelopeSerializer, description="Forbidden."),
            404: OpenApiResponse(response=ErrorEnvelopeSerializer, description="Not found."),
        },
    )
    def get(
        self,
        request: Request,
        workspace_id: uuid.UUID,
        member_id: uuid.UUID,
    ) -> Response:
        del workspace_id
        ctx = get_request_workspace_context(request)
        keys = selectors.list_member_created_active_keys(
            workspace_id=ctx.workspace_id,
            member_id=member_id,
        )
        if keys is None:
            raise NotFound("Member not found.")
        return Response(
            MemberCreatedKeySerializer(keys, many=True).data,
            status=status.HTTP_200_OK,
        )
