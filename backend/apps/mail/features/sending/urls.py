from __future__ import annotations

from django.urls import URLPattern, URLResolver, path

from apps.mail.features.sending.views import EmailBatchView, EmailDetailView, EmailSendView

v1_urlpatterns: list[URLPattern | URLResolver] = [
    path("emails", EmailSendView.as_view(), name="v1-email-send"),
    # Before the detail route, so "batch" is never read as an email id.
    path("emails/batch", EmailBatchView.as_view(), name="v1-email-batch"),
    path("emails/<str:message_id>", EmailDetailView.as_view(), name="v1-email-detail"),
]
