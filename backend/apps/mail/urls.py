from __future__ import annotations

from django.urls import URLPattern, URLResolver

from apps.mail.features.domains.urls import urlpatterns as domains_urlpatterns
from apps.mail.features.logs.urls import urlpatterns as logs_urlpatterns
from apps.mail.features.sending.urls import v1_urlpatterns as sending_v1_urlpatterns
from apps.mail.features.sns_feedback.urls import webhook_urlpatterns as sns_webhook_urlpatterns
from apps.mail.features.suppressions.urls import urlpatterns as suppressions_urlpatterns

# Dashboard endpoints under `/api/` (session plane).
urlpatterns: list[URLPattern | URLResolver] = [
    *domains_urlpatterns,
    *logs_urlpatterns,
    *suppressions_urlpatterns,
]

# Public developer API under `/v1/` (API key plane).
v1_urlpatterns: list[URLPattern | URLResolver] = [*sending_v1_urlpatterns]

# Provider webhooks under `/webhooks/` (Amazon signs each message; ADR-0022).
webhook_urlpatterns: list[URLPattern | URLResolver] = [*sns_webhook_urlpatterns]
