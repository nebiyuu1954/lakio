from __future__ import annotations

from django.urls import URLPattern, URLResolver

from apps.mail.features.domains.urls import urlpatterns as domains_urlpatterns
from apps.mail.features.sending.urls import v1_urlpatterns as sending_v1_urlpatterns

# Dashboard endpoints under `/api/` (session plane).
urlpatterns: list[URLPattern | URLResolver] = [*domains_urlpatterns]

# Public developer API under `/v1/` (API key plane).
v1_urlpatterns: list[URLPattern | URLResolver] = [*sending_v1_urlpatterns]
