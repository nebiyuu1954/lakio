"""Verification tests for Swagger UI, ReDoc, and OpenAPI schema security gating."""

from __future__ import annotations

import pytest
from django.test import override_settings
from rest_framework.test import APIClient

from apps.accounts.models import User


@pytest.mark.django_db
@override_settings(DEBUG=True, ENABLE_API_DOCS=True)
def test_api_docs_accessible_in_debug_with_csrf_and_error_envelope() -> None:
    """DEBUG=True serves OpenAPI JSON, Swagger UI (setting csrftoken), and ReDoc."""
    client = APIClient()

    swagger_resp = client.get("/api/docs/")
    assert swagger_resp.status_code == 200
    assert "SwaggerUIBundle" in swagger_resp.content.decode("utf-8")
    assert "csrftoken" in swagger_resp.cookies

    redoc_resp = client.get("/api/redoc/")
    assert redoc_resp.status_code == 200

    schema_resp = client.get(
        "/api/schema/",
        headers={"Accept": "application/vnd.oai.openapi+json"},
    )
    assert schema_resp.status_code == 200
    schema = schema_resp.json()
    assert schema["info"]["title"] == "Lakio API"
    assert "ErrorEnvelope" in schema["components"]["schemas"]
    tag_names = {tag["name"] for tag in schema.get("tags", [])}
    assert {"Auth", "Workspaces", "Invitations", "Audit"}.issubset(tag_names)
    assert "/api/auth/login" in schema["paths"]
    assert "/api/workspaces" in schema["paths"]
    assert "/api/invitations/accept" in schema["paths"]
    assert "/api/workspaces/{workspace_id}/audit-events" in schema["paths"]
    assert "/api/schema/" not in schema["paths"]


@pytest.mark.django_db
@override_settings(DEBUG=False, ENABLE_API_DOCS=False)
def test_api_docs_disabled_by_default_in_production() -> None:
    """Production defaults (ENABLE_API_DOCS=False) hide schema, Swagger UI, and ReDoc as 404."""
    client = APIClient()
    for path in ("/api/schema/", "/api/docs/", "/api/redoc/"):
        assert client.get(path).status_code == 404


@pytest.mark.django_db
@override_settings(DEBUG=False, ENABLE_API_DOCS=True)
def test_api_docs_require_staff_when_explicitly_enabled_in_non_debug() -> None:
    """When ENABLE_API_DOCS=True under DEBUG=False, only staff/admin users gain access."""
    regular = User.objects.create_user(email="dev.docs@fintech.et", password="StrongPassword123!")
    staff = User.objects.create_user(
        email="staff.docs@fintech.et",
        password="StrongPassword123!",
        is_staff=True,
    )

    anon_client = APIClient()
    for path in ("/api/schema/", "/api/docs/", "/api/redoc/"):
        assert anon_client.get(path).status_code == 403

    regular_client = APIClient()
    regular_client.force_authenticate(user=regular)
    for path in ("/api/schema/", "/api/docs/", "/api/redoc/"):
        assert regular_client.get(path).status_code == 403

    staff_client = APIClient()
    staff_client.force_authenticate(user=staff)
    assert staff_client.get("/api/docs/").status_code == 200
    assert staff_client.get("/api/redoc/").status_code == 200
    assert (
        staff_client.get(
            "/api/schema/",
            headers={"Accept": "application/vnd.oai.openapi+json"},
        ).status_code
        == 200
    )
