from __future__ import annotations

from django.urls import URLPattern, URLResolver, include, path

urlpatterns: list[URLPattern | URLResolver] = [
    path("auth/", include("apps.accounts.features.auth.urls")),
    path("", include("apps.accounts.features.api_keys.urls")),
    path("", include("apps.accounts.features.workspaces.urls")),
    path("", include("apps.accounts.features.invitations.urls")),
    path("", include("apps.accounts.features.audit.urls")),
]
