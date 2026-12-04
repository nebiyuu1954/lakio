from __future__ import annotations

from django.urls import URLPattern, URLResolver, path

from apps.accounts.features.api_keys.views import (
    WorkspaceApiKeyListCreateView,
    WorkspaceApiKeyRevokeView,
)

urlpatterns: list[URLPattern | URLResolver] = [
    path(
        "workspaces/<uuid:workspace_id>/api-keys",
        WorkspaceApiKeyListCreateView.as_view(),
        name="workspace-api-key-list-create",
    ),
    path(
        "workspaces/<uuid:workspace_id>/api-keys/<uuid:key_id>",
        WorkspaceApiKeyRevokeView.as_view(),
        name="workspace-api-key-revoke",
    ),
]
