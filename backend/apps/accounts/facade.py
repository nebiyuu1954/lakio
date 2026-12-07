"""Public Python facade exposed by `accounts` to sibling apps (`mail`, `billing`)."""

from __future__ import annotations

import uuid
from dataclasses import dataclass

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
