from __future__ import annotations

from django.urls import URLPattern, URLResolver, path

from apps.mail.features.logs.views import MessageDetailView, MessageListView

urlpatterns: list[URLPattern | URLResolver] = [
    path(
        "workspaces/<uuid:workspace_id>/messages",
        MessageListView.as_view(),
        name="workspace-message-list",
    ),
    path(
        "workspaces/<uuid:workspace_id>/messages/<uuid:message_id>",
        MessageDetailView.as_view(),
        name="workspace-message-detail",
    ),
]
