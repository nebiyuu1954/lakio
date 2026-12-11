from __future__ import annotations

from django.urls import URLPattern, URLResolver, path

from apps.mail.features.suppressions.views import SuppressionDetailView, SuppressionListCreateView

urlpatterns: list[URLPattern | URLResolver] = [
    path(
        "workspaces/<uuid:workspace_id>/suppressions",
        SuppressionListCreateView.as_view(),
        name="workspace-suppression-list-create",
    ),
    path(
        "workspaces/<uuid:workspace_id>/suppressions/<uuid:suppression_id>",
        SuppressionDetailView.as_view(),
        name="workspace-suppression-detail",
    ),
]
