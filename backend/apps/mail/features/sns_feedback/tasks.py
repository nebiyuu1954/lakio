"""The `feedback` queue job that applies Amazon's reports (docs/features/mail/ses-feedback.md)."""

from __future__ import annotations

import uuid

from celery import shared_task

from apps.mail.features.sns_feedback import services

PROCESS_SES_REPORT_TASK = "mail.process_ses_report"


@shared_task(name=PROCESS_SES_REPORT_TASK)  # type: ignore[untyped-decorator]
def process_ses_report(report_id: str) -> None:
    """Apply one saved report; running it twice changes nothing the second time."""
    services.apply_report(uuid.UUID(report_id))
