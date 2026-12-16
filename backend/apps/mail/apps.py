from __future__ import annotations

from django.apps import AppConfig


class MailConfig(AppConfig):
    """Django AppConfig for the mail delivery core app."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.mail"
    label = "mail"

    def ready(self) -> None:
        # Register feature tasks with Celery; autodiscovery only finds `<app>/tasks.py`.
        from apps.mail.features.domains import tasks as domain_tasks  # noqa: F401
        from apps.mail.features.sending import tasks  # noqa: F401
        from apps.mail.features.sns_feedback import tasks as feedback_tasks  # noqa: F401
        from apps.mail.features.sweeps import tasks as sweep_tasks  # noqa: F401
