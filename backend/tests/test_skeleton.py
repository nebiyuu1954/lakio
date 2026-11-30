from __future__ import annotations

from django.apps import apps
from django.conf import settings
from django.urls import reverse

from config.celery import app as celery_app


def test_domain_apps_registered() -> None:
    """All three modular-monolith apps are installed with expected labels."""
    labels = {app_config.label for app_config in apps.get_app_configs()}
    assert {"accounts", "mail", "billing"}.issubset(labels)
    assert settings.AUTH_USER_MODEL == "accounts.User"


def test_admin_url_resolves() -> None:
    """Root URL configuration resolves the built-in Django admin route."""
    assert reverse("admin:index") == "/admin/"


def test_celery_configuration() -> None:
    """Celery app initializes cleanly with JSON serialization settings."""
    assert celery_app.main == "lakio"
    assert settings.CELERY_TASK_SERIALIZER == "json"
    assert settings.CELERY_TASK_ALWAYS_EAGER is False
