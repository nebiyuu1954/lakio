from __future__ import annotations

import secrets
import uuid
from datetime import timedelta
from typing import Any

from django.db import transaction
from django.utils import timezone
from rest_framework import status
from rest_framework.exceptions import NotFound

from apps.accounts.features.audit.services import record_audit_event
from apps.accounts.models import ApiKey, User, Workspace, WorkspaceMembership
from core.crypto import get_current_pepper, hmac_sha256_hex
from core.exceptions import DomainError

_KEY_RANDOM_BYTES = 16
_KEY_PREFIXES: dict[str, str] = {
    ApiKey.Environment.LIVE: "lk_live_",
    ApiKey.Environment.TEST: "lk_test_",
}
_FULL_ACCESS_ROLES = frozenset({WorkspaceMembership.Role.OWNER, WorkspaceMembership.Role.ADMIN})
_REVOKE_ROLES = frozenset({WorkspaceMembership.Role.OWNER, WorkspaceMembership.Role.ADMIN})
_SENDING_ACCESS_ROLES = frozenset(
    {
        WorkspaceMembership.Role.OWNER,
        WorkspaceMembership.Role.ADMIN,
        WorkspaceMembership.Role.DEVELOPER,
    }
)


class InsufficientRoleError(DomainError):
    """Raised when a member's role cannot manage the requested API key scope."""

    default_code = "INSUFFICIENT_ROLE"
    default_message = "Your role cannot perform this API key action."
    status_code = status.HTTP_403_FORBIDDEN


def generate_raw_key(*, environment: str) -> str:
    """Build an `lk_live_` / `lk_test_` prefix plus 32 random hex characters."""
    key_prefix = _KEY_PREFIXES[ApiKey.Environment(environment)]
    return f"{key_prefix}{secrets.token_hex(_KEY_RANDOM_BYTES)}"


def check_key_role(*, role: str | None, scopes: list[str]) -> None:
    """Require `DEVELOPER`+ to create keys and `ADMIN`+ for `full_access` keys."""
    if role is None or role not in _SENDING_ACCESS_ROLES:
        raise InsufficientRoleError(
            "Only workspace OWNERs, ADMINs, and DEVELOPERs may create API keys.",
            details={"required_roles": sorted(_SENDING_ACCESS_ROLES)},
        )
    if ApiKey.Scope.FULL_ACCESS in scopes and role not in _FULL_ACCESS_ROLES:
        raise InsufficientRoleError(
            "Only workspace OWNERs and ADMINs may issue full_access API keys.",
            details={"required_roles": sorted(_FULL_ACCESS_ROLES)},
        )


def check_revoke_role(*, role: str | None) -> None:
    """Require `ADMIN` or `OWNER` to revoke any key, regardless of its scopes."""
    if role is None or role not in _REVOKE_ROLES:
        raise InsufficientRoleError(
            "Only workspace OWNERs and ADMINs may revoke API keys.",
            details={"required_roles": sorted(_REVOKE_ROLES)},
        )


def create_api_key(
    *,
    workspace_id: uuid.UUID,
    actor: User,
    role: str | None,
    name: str,
    environment: str,
    scopes: list[str],
    expires_in_days: int | None = None,
) -> tuple[ApiKey, str]:
    """Persist a hashed scoped key, log `api_key.created`, and return the one-time secret."""
    check_key_role(role=role, scopes=scopes)
    raw_key = generate_raw_key(environment=environment)
    pepper_version, pepper = get_current_pepper()
    now = timezone.now()
    expires_at = now + timedelta(days=expires_in_days) if expires_in_days is not None else None

    with transaction.atomic():
        key = ApiKey.objects.create(
            workspace_id=workspace_id,
            name=name,
            environment=environment,
            pepper_version=pepper_version,
            prefix=raw_key[:16],
            key_hash=hmac_sha256_hex(raw_key, pepper),
            scopes=scopes,
            created_by=actor,
            expires_at=expires_at,
        )
        record_audit_event(
            workspace_id=workspace_id,
            actor=actor,
            action="api_key.created",
            target_type="ApiKey",
            target_id=key.id,
            metadata={
                "name": key.name,
                "prefix": key.prefix,
                "environment": environment,
                "scopes": scopes,
                "expires_in_days": expires_in_days,
                "expires_at": key.expires_at.isoformat() if key.expires_at is not None else None,
            },
        )
    assert isinstance(key, ApiKey)
    return key, raw_key


def revoke_api_key(
    *,
    workspace_id: uuid.UUID,
    actor: User,
    role: str | None,
    key_id: uuid.UUID,
) -> ApiKey:
    """Revoke a key inside `workspace_id` (`404` on foreign IDs, idempotent on repeats)."""
    with transaction.atomic():
        key = (
            ApiKey.objects.for_workspace(workspace_id).select_for_update().filter(id=key_id).first()
        )
        if key is None:
            raise NotFound("API key not found.")
        assert isinstance(key, ApiKey)
        check_revoke_role(role=role)
        if key.revoked_at is not None:
            return key

        workspace = Workspace.objects.only("status").get(pk=workspace_id)
        key.revoked_at = timezone.now()
        key.revoked_by = actor
        key.save(update_fields=["revoked_at", "revoked_by", "updated_at"])
        record_audit_event(
            workspace_id=workspace_id,
            actor=actor,
            action="api_key.revoked",
            target_type="ApiKey",
            target_id=key.id,
            metadata={"name": key.name, "prefix": key.prefix, "during_status": workspace.status},
        )
    assert isinstance(key, ApiKey)
    return key


def record_api_key_denial(
    *,
    workspace_id: uuid.UUID,
    actor: User,
    action: str,
    metadata: dict[str, Any] | None = None,
) -> None:
    """Record a denied create/revoke attempt without exposing secrets or key hashes."""
    with transaction.atomic():
        record_audit_event(
            workspace_id=workspace_id,
            actor=actor,
            action=action,
            target_type="ApiKey",
            metadata=metadata,
        )
