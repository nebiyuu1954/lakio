"""Background jobs for sending domains (docs/features/mail/domains.md)."""

from __future__ import annotations

import logging

from celery import shared_task
from django.db import transaction

from apps.accounts.facade import get_workspace_state
from apps.mail.features.domains import services, ses
from apps.mail.models import Domain

logger = logging.getLogger(__name__)

CHECK_PENDING_DOMAINS_TASK = "mail.check_pending_domains"
DELETE_SES_IDENTITY_TASK = "mail.delete_ses_identity"
_CLEANUP_RETRY_SECONDS = 60
_CLEANUP_MAX_RETRIES = 10


@shared_task(name=CHECK_PENDING_DOMAINS_TASK)  # type: ignore[untyped-decorator]
def check_pending_domains() -> int:
    """Ask SES about every `PENDING` domain and record each answer (ADR-0018, DM-7).

    Verified domains are not watched here; DNS drift checks arrive in M5. Returns how
    many domains were checked.
    """
    checked = 0
    pending = Domain.objects.filter(status=Domain.Status.PENDING).values_list("id", "workspace_id")
    for domain_id, workspace_id in pending:
        workspace = get_workspace_state(workspace_id=workspace_id)
        if workspace is None or workspace.is_disabled:
            continue
        # Re-read the row: it may have been verified or deleted since the list was made.
        domain = (
            Domain.objects.for_workspace(workspace_id)
            .filter(pk=domain_id, status=Domain.Status.PENDING)
            .first()
        )
        if domain is None:
            continue
        try:
            state = ses.get_dkim_state(domain.name)
        except ses.SesUnavailableError:
            logger.warning("Pending domain check skipped: SES unavailable [domain=%s]", domain.id)
            continue
        services.apply_dkim_state(domain, state, actor=None)
        checked += 1
    return checked


@shared_task(  # type: ignore[untyped-decorator]
    bind=True,
    name=DELETE_SES_IDENTITY_TASK,
    max_retries=_CLEANUP_MAX_RETRIES,
)
def delete_ses_identity(self: object, name: str) -> None:
    """Remove a deleted domain's SES identity, unless the name was added again meanwhile."""
    try:
        with transaction.atomic():
            services.lock_name(name)
            # Across workspaces on purpose: any row with this name still needs the identity.
            if Domain.objects.filter(name=name).exists():
                logger.info("SES identity kept: name in use again [domain=%s]", name)
                return
            ses.delete_identity(name)
    except ses.SesUnavailableError as exc:
        raise self.retry(exc=exc, countdown=_CLEANUP_RETRY_SECONDS) from exc  # type: ignore[attr-defined]
