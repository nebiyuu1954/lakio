from __future__ import annotations

from django.urls import URLPattern, path

from apps.mail.features.sns_feedback import views

# Provider webhooks under `/webhooks/` (neither the session nor the API key plane).
webhook_urlpatterns: list[URLPattern] = [
    path("ses/", views.ses_report, name="webhook-ses"),
]
