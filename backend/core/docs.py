"""Guarded OpenAPI schema, Swagger UI, and ReDoc views (`ENABLE_API_DOCS` + `IsAdminUser`)."""

from __future__ import annotations

from typing import Any, cast

from django.conf import settings
from django.http import Http404, HttpRequest, HttpResponseBase
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import ensure_csrf_cookie
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import AllowAny, BasePermission, IsAdminUser


class _ApiDocsGateMixin:
    """Disable docs in prod unless `ENABLE_API_DOCS=True`, and require staff when `DEBUG=False`."""

    authentication_classes = (SessionAuthentication,)

    def dispatch(self, request: HttpRequest, *args: Any, **kwargs: Any) -> HttpResponseBase:
        if not settings.ENABLE_API_DOCS:
            raise Http404("API documentation is disabled.")
        return cast(HttpResponseBase, super().dispatch(request, *args, **kwargs))  # type: ignore[misc]

    def get_permissions(self) -> list[BasePermission]:
        if settings.DEBUG:
            return [AllowAny()]
        return [IsAdminUser()]


class LakioSchemaView(_ApiDocsGateMixin, SpectacularAPIView):  # type: ignore[misc]
    """OpenAPI 3.0 schema endpoint (`/api/schema/`)."""


@method_decorator(ensure_csrf_cookie, name="dispatch")
class LakioSwaggerView(_ApiDocsGateMixin, SpectacularSwaggerView):  # type: ignore[misc]
    """Interactive Swagger UI setting `csrftoken` cookie on page load (`/api/docs/`)."""


class LakioRedocView(_ApiDocsGateMixin, SpectacularRedocView):  # type: ignore[misc]
    """ReDoc reference documentation view (`/api/redoc/`)."""
