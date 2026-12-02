"""Shared DRF permission classes enforcing workspace tenancy, lifecycle state, and RBAC."""

from __future__ import annotations

import uuid
from typing import Protocol, cast

from rest_framework import status as http_status
from rest_framework.exceptions import NotFound
from rest_framework.permissions import BasePermission
from rest_framework.request import Request
from rest_framework.views import APIView

from apps.accounts.facade import WorkspaceContextDTO, get_workspace_context
from apps.accounts.models import Workspace
from core.exceptions import DomainError

WRITE_METHODS = frozenset({"POST", "PUT", "PATCH", "DELETE"})


class WorkspaceDisabledError(DomainError):
    """Raised when a mutating request targets a suspended or archived workspace."""

    default_code = "WORKSPACE_DISABLED"
    default_message = "Workspace is suspended or archived."
    status_code = http_status.HTTP_403_FORBIDDEN


class _SupportsWorkspaceContextAuth(Protocol):
    def to_workspace_ctx(self) -> WorkspaceContextDTO: ...


def get_request_workspace_context(request: Request) -> WorkspaceContextDTO:
    """Return the `WorkspaceContextDTO` attached by `IsWorkspaceMember`."""
    ctx = getattr(request, "workspace_ctx", None)
    if not isinstance(ctx, WorkspaceContextDTO):
        raise RuntimeError("Workspace context was not attached to the request.")
    return ctx


def get_request_membership_role(request: Request) -> str | None:
    """Return the active user's `WorkspaceMembership.role` attached by `IsWorkspaceMember`."""
    role = getattr(request, "membership_role", None)
    return role if isinstance(role, str) else None


class IsWorkspaceMember(BasePermission):
    """Verify workspace membership (returning 404 on non-membership) and disabled state."""

    def has_permission(self, request: Request, view: APIView) -> bool:
        auth_obj = getattr(request, "auth", None)
        if auth_obj is not None and hasattr(auth_obj, "to_workspace_ctx"):
            ctx = cast(_SupportsWorkspaceContextAuth, auth_obj).to_workspace_ctx()
            request.workspace_ctx = ctx  # type: ignore[attr-defined]
            request.membership_role = None  # type: ignore[attr-defined]
            return self._check_not_disabled(request, view, ctx)

        user = getattr(request, "user", None)
        if user is None or not getattr(user, "is_authenticated", False):
            return False

        raw_workspace_id = view.kwargs.get("workspace_id")
        try:
            workspace_id = (
                raw_workspace_id
                if isinstance(raw_workspace_id, uuid.UUID)
                else uuid.UUID(str(raw_workspace_id))
            )
        except (TypeError, ValueError) as exc:
            raise NotFound("Workspace not found.") from exc

        ctx_or_none = get_workspace_context(user_id=user.id, workspace_id=workspace_id)
        if ctx_or_none is None:
            # Raise NotFound rather than returning False so non-members never receive 403.
            raise NotFound("Workspace not found.")

        request.workspace_ctx = ctx_or_none  # type: ignore[attr-defined]
        request.membership_role = ctx_or_none.role  # type: ignore[attr-defined]
        return self._check_not_disabled(request, view, ctx_or_none)

    def _check_not_disabled(
        self,
        request: Request,
        view: APIView,
        ctx: WorkspaceContextDTO,
    ) -> bool:
        if request.method in WRITE_METHODS and ctx.is_disabled:
            allow_when_suspended = bool(getattr(view, "allow_when_suspended", False))
            if ctx.status == Workspace.Status.SUSPENDED and allow_when_suspended:
                return True
            raise WorkspaceDisabledError(
                details={
                    "status": ctx.status,
                    "suspended_reason": ctx.suspended_reason,
                },
            )
        return True


def HasWorkspaceRole(*allowed_roles: str) -> type[BasePermission]:
    """Build a DRF permission class requiring `membership_role` to be in `allowed_roles`."""
    allowed_set = frozenset(allowed_roles)

    class _RolePermission(BasePermission):
        """Restrict access to workspace members holding one of the permitted roles."""

        def has_permission(self, request: Request, view: APIView) -> bool:
            del view
            role = get_request_membership_role(request)
            return role is not None and role in allowed_set

    _RolePermission.__name__ = f"HasWorkspaceRole_{'_'.join(sorted(allowed_set))}"
    _RolePermission.__qualname__ = _RolePermission.__name__
    return _RolePermission
