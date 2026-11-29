from __future__ import annotations

from django.apps import AppConfig


class AccountsConfig(AppConfig):
    """Django AppConfig for the accounts domain app."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.accounts"
    label = "accounts"
