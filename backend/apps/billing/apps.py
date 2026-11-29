from __future__ import annotations

from django.apps import AppConfig


class BillingConfig(AppConfig):
    """Django AppConfig for the billing domain app."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.billing"
    label = "billing"
