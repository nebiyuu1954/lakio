"""Timed maintenance jobs, run by Celery beat on the `maintenance` queue (ADR-0025)."""

from __future__ import annotations

from celery import shared_task

from apps.mail.features.sweeps import services

REQUEUE_STUCK_QUEUED_TASK = "mail.sweep_stuck_queued"
FAIL_STUCK_SENDING_TASK = "mail.sweep_stuck_sending"
REQUEUE_REPORTS_TASK = "mail.sweep_unprocessed_reports"
DELETE_IDEMPOTENCY_KEYS_TASK = "mail.sweep_expired_idempotency_keys"
APPLY_RETENTION_TASK = "mail.sweep_retention"


@shared_task(name=REQUEUE_STUCK_QUEUED_TASK)  # type: ignore[untyped-decorator]
def sweep_stuck_queued() -> int:
    return services.requeue_stuck_queued()


@shared_task(name=FAIL_STUCK_SENDING_TASK)  # type: ignore[untyped-decorator]
def sweep_stuck_sending() -> int:
    return services.fail_stuck_sending()


@shared_task(name=REQUEUE_REPORTS_TASK)  # type: ignore[untyped-decorator]
def sweep_unprocessed_reports() -> int:
    return services.requeue_unprocessed_reports()


@shared_task(name=DELETE_IDEMPOTENCY_KEYS_TASK)  # type: ignore[untyped-decorator]
def sweep_expired_idempotency_keys() -> int:
    return services.delete_expired_idempotency_keys()


@shared_task(name=APPLY_RETENTION_TASK)  # type: ignore[untyped-decorator]
def sweep_retention() -> dict[str, int]:
    return {
        "bodies_erased": services.erase_old_bodies(),
        "reports_deleted": services.delete_old_reports(),
    }
