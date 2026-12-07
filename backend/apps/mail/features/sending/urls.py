from __future__ import annotations

from django.urls import URLPattern, URLResolver, path

from apps.mail.features.sending.views import EmailDetailView, EmailSendView

v1_urlpatterns: list[URLPattern | URLResolver] = [
    path("emails", EmailSendView.as_view(), name="v1-email-send"),
    path("emails/<str:message_id>", EmailDetailView.as_view(), name="v1-email-detail"),
]
