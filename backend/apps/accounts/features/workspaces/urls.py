from __future__ import annotations

from django.urls import URLPattern, URLResolver, path

from apps.accounts.features.workspaces.views import (
    WorkspaceArchiveView,
    WorkspaceDetailView,
    WorkspaceListCreateView,
    WorkspaceMemberCreatedKeysView,
    WorkspaceMemberDetailView,
    WorkspaceMemberListView,
    WorkspaceSubmitReviewView,
    WorkspaceTransferOwnershipView,
)

urlpatterns: list[URLPattern | URLResolver] = [
    path("workspaces", WorkspaceListCreateView.as_view(), name="workspace-list-create"),
    path("workspaces/<uuid:workspace_id>", WorkspaceDetailView.as_view(), name="workspace-detail"),
    path(
        "workspaces/<uuid:workspace_id>/submit-review",
        WorkspaceSubmitReviewView.as_view(),
        name="workspace-submit-review",
    ),
    path(
        "workspaces/<uuid:workspace_id>/archive",
        WorkspaceArchiveView.as_view(),
        name="workspace-archive",
    ),
    path(
        "workspaces/<uuid:workspace_id>/transfer-ownership",
        WorkspaceTransferOwnershipView.as_view(),
        name="workspace-transfer-ownership",
    ),
    path(
        "workspaces/<uuid:workspace_id>/members",
        WorkspaceMemberListView.as_view(),
        name="workspace-member-list",
    ),
    path(
        "workspaces/<uuid:workspace_id>/members/<uuid:member_id>",
        WorkspaceMemberDetailView.as_view(),
        name="workspace-member-detail",
    ),
    path(
        "workspaces/<uuid:workspace_id>/members/<uuid:member_id>/created-keys",
        WorkspaceMemberCreatedKeysView.as_view(),
        name="workspace-member-created-keys",
    ),
]
