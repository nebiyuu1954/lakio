"""Public Python facade exposed by `accounts` to sibling apps (`mail`, `billing`)."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from typing import Any

from rest_framework.request import Request

from apps.accounts.features.api_keys.authentication import ApiKeyAuthentication
from apps.accounts.models import ApiKey, Workspace, WorkspaceMembership


@dataclass(frozen=True)
class WorkspaceContextDTO:
    """Immutable tenant & role context resolved from PostgreSQL for a request."""

    workspace_id: uuid.UUID
    workspace_name: str
    status: str
    suspended_reason: str | None
    is_disabled: bool
    is_writable: bool
    role: str | None


def get_workspace_context(
    *,
    user_id: uuid.UUID,
    workspace_id: uuid.UUID,
) -> WorkspaceContextDTO | None:
    """Look up a user's live workspace context and role directly from PostgreSQL."""
    membership = (
        WorkspaceMembership.objects.for_workspace(workspace_id)
        .select_related("workspace")
        .filter(user_id=user_id)
        .first()
    )
    if membership is None:
        return None

    workspace = membership.workspace
    return WorkspaceContextDTO(
        workspace_id=workspace.id,
        workspace_name=workspace.name,
        status=workspace.status,
        suspended_reason=workspace.suspended_reason,
        is_disabled=workspace.is_disabled,
        is_writable=workspace.is_writable,
        role=membership.role,
    )


@dataclass(frozen=True)
class ApiKeyPrincipalDTO:
    """Immutable view of the API key and workspace behind one `/v1` request."""

    key_id: uuid.UUID
    workspace_id: uuid.UUID
    environment: str
    scopes: tuple[str, ...]
    workspace_status: str
    workspace_is_disabled: bool

    @property
    def is_test(self) -> bool:
        """Return True for `lk_test_` (sandbox) keys."""
        return self.environment == ApiKey.Environment.TEST

    @property
    def workspace_is_active(self) -> bool:
        """Return True when the workspace may send live email (`ACTIVE`)."""
        return self.workspace_status == Workspace.Status.ACTIVE

    def has_any_scope(self, *scopes: str) -> bool:
        """Return True when the key holds at least one of `scopes`."""
        return any(scope in self.scopes for scope in scopes)


SENDING_SCOPES: tuple[str, ...] = (
    ApiKey.Scope.SENDING_ACCESS.value,
    ApiKey.Scope.FULL_ACCESS.value,
)


def authenticate_api_key(request: Request) -> ApiKeyPrincipalDTO | None:
    """Resolve the request's `Bearer` API key, or return None when no key was sent.

    Raises DRF `AuthenticationFailed` (`401 INVALID_API_KEY`) for a bad, revoked,
    or expired key, exactly like the accounts API key plane.
    """
    resolved = ApiKeyAuthentication().authenticate(request)
    if resolved is None:
        return None
    _, key = resolved
    workspace = key.workspace
    return ApiKeyPrincipalDTO(
        key_id=key.id,
        workspace_id=workspace.id,
        environment=key.environment,
        scopes=tuple(key.scopes),
        workspace_status=workspace.status,
        workspace_is_disabled=workspace.is_disabled,
    )


@dataclass(frozen=True)
class WorkspaceStateDTO:
    """A workspace's lifecycle state, read fresh from PostgreSQL."""

    workspace_id: uuid.UUID
    status: str
    is_active: bool
    is_disabled: bool


def get_workspace_state(*, workspace_id: uuid.UUID) -> WorkspaceStateDTO | None:
    """Return the workspace's current state, or None if it does not exist.

    Background jobs call this right before acting, instead of trusting state that was
    true when the job was queued (ADR-0006, WK-5).
    """
    workspace = Workspace.objects.filter(pk=workspace_id).first()
    if workspace is None:
        return None
    return WorkspaceStateDTO(
        workspace_id=workspace.id,
        status=workspace.status,
        is_active=workspace.status == Workspace.Status.ACTIVE,
        is_disabled=workspace.is_disabled,
    )


# Workspace roles, for sibling apps' role rules (docs/architecture/tenancy.md).
WorkspaceRole = WorkspaceMembership.Role


def record_workspace_audit_event(
    *,
    workspace_id: uuid.UUID,
    actor: Any,
    action: str,
    target_type: str,
    target_id: uuid.UUID | None = None,
    metadata: dict[str, Any] | None = None,
    by_platform: bool = False,
) -> None:
    """Record an audit event for a sibling app (call inside its `transaction.atomic()`).

    `actor` is the request's user, or None for background jobs. `by_platform` marks an
    action by Lakio staff, shown to customers as "Lakio team".
    """
    from apps.accounts.features.audit.services import record_audit_event

    record_audit_event(
        workspace_id=workspace_id,
        actor=actor,
        action=action,
        target_type=target_type,
        target_id=target_id,
        metadata=metadata,
        by_platform=by_platform,
    )


# Dashboard permission helpers for sibling apps' session-plane views. Imported last
# because `permissions` itself imports the DTOs above.
from apps.accounts.permissions import (  # noqa: E402
    HasWorkspaceRole,
    IsWorkspaceMember,
    get_request_membership_role,
    get_request_workspace_context,
)

__all__ = [
    "SENDING_SCOPES",
    "ApiKeyPrincipalDTO",
    "HasWorkspaceRole",
    "IsWorkspaceMember",
    "WorkspaceContextDTO",
    "WorkspaceRole",
    "WorkspaceStateDTO",
    "authenticate_api_key",
    "get_request_membership_role",
    "get_request_workspace_context",
    "get_workspace_context",
    "get_workspace_state",
    "record_workspace_audit_event",
]
