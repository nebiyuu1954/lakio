from __future__ import annotations

from django.urls import URLPattern, URLResolver, path

from apps.accounts.features.audit.views import AuditEventListView

urlpatterns: list[URLPattern | URLResolver] = [
    path(
        "workspaces/<uuid:workspace_id>/audit-events",
        AuditEventListView.as_view(),
        name="workspace-audit-events",
    ),
]
