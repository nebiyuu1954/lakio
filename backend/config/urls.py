from __future__ import annotations

from django.contrib import admin
from django.urls import URLPattern, URLResolver, include, path

from apps.mail.urls import v1_urlpatterns as mail_v1_urlpatterns
from apps.mail.urls import webhook_urlpatterns as mail_webhook_urlpatterns
from core.docs import LakioRedocView, LakioSchemaView, LakioSwaggerView

urlpatterns: list[URLPattern | URLResolver] = [
    path("admin/", admin.site.urls),
    path("api/schema/", LakioSchemaView.as_view(), name="api-schema"),
    path("api/docs/", LakioSwaggerView.as_view(url_name="api-schema"), name="api-docs"),
    path("api/redoc/", LakioRedocView.as_view(url_name="api-schema"), name="api-redoc"),
    path("api/", include("apps.accounts.urls")),
    path("api/", include("apps.mail.urls")),
    path("v1/", include(mail_v1_urlpatterns)),
    path("webhooks/", include(mail_webhook_urlpatterns)),
]
