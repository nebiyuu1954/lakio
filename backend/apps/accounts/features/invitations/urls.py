from __future__ import annotations

from django.urls import URLPattern, URLResolver, path

from apps.accounts.features.invitations.views import (
    InvitationAcceptView,
    WorkspaceInvitationListCreateView,
    WorkspaceInvitationRevokeView,
)

urlpatterns: list[URLPattern | URLResolver] = [
    path(
        "workspaces/<uuid:workspace_id>/invitations",
        WorkspaceInvitationListCreateView.as_view(),
        name="workspace-invitation-list-create",
    ),
    path(
        "workspaces/<uuid:workspace_id>/invitations/<uuid:invitation_id>",
        WorkspaceInvitationRevokeView.as_view(),
        name="workspace-invitation-revoke",
    ),
    path(
        "invitations/accept",
        InvitationAcceptView.as_view(),
        name="invitation-accept",
    ),
]
