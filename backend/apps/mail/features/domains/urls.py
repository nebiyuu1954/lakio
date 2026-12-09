from __future__ import annotations

from django.urls import URLPattern, URLResolver, path

from apps.mail.features.domains.views import (
    DomainDetailView,
    DomainListCreateView,
    DomainVerifyView,
)

urlpatterns: list[URLPattern | URLResolver] = [
    path(
        "workspaces/<uuid:workspace_id>/domains",
        DomainListCreateView.as_view(),
        name="workspace-domain-list-create",
    ),
    path(
        "workspaces/<uuid:workspace_id>/domains/<uuid:domain_id>",
        DomainDetailView.as_view(),
        name="workspace-domain-detail",
    ),
    path(
        "workspaces/<uuid:workspace_id>/domains/<uuid:domain_id>/verify",
        DomainVerifyView.as_view(),
        name="workspace-domain-verify",
    ),
]
