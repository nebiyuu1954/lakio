from __future__ import annotations

from django.apps import AppConfig


class MailConfig(AppConfig):
    """Django AppConfig for the mail delivery core app."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.mail"
    label = "mail"
