from __future__ import annotations

import json
import uuid
from typing import Any

import pytest
from django.core.exceptions import PermissionDenied as DjangoPermissionDenied
from django.http import Http404, HttpRequest, HttpResponse, JsonResponse
from django.test import RequestFactory, override_settings
from rest_framework import authentication, exceptions, serializers, status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from core.exceptions import DomainError
from core.middleware import RequestIDMiddleware, get_current_request_id


class _DummyBearerAuthentication(authentication.BaseAuthentication):
    """Test authenticator returning a WWW-Authenticate Bearer header for 401 checks."""

    def authenticate(self, request: Request) -> None:
        return None

    def authenticate_header(self, request: Request) -> str:
        return 'Bearer realm="lakio"'


class _SampleSerializer(serializers.Serializer[dict[str, Any]]):
    email = serializers.EmailField()


class _RaisingAPIView(APIView):
    """Test-only DRF view triggering specific exception paths."""

    authentication_classes = ()
    permission_classes = ()
    mode: str = "ok"

    def get(self, request: Request) -> Response:
        if self.mode == "ok":
            return Response(
                {
                    "request_id": getattr(request, "request_id", None),
                    "ctx_request_id": get_current_request_id(),
                }
            )
        if self.mode == "validation":
            serializer = _SampleSerializer(data={"email": "not-an-email"})
            serializer.is_valid(raise_exception=True)
        if self.mode == "auth_failed":
            raise exceptions.AuthenticationFailed("Invalid API key.", code="invalid_api_key")
        if self.mode == "permission_denied":
            raise exceptions.PermissionDenied("Workspace is suspended or archived.")
        if self.mode == "django_permission_denied":
            raise DjangoPermissionDenied("Forbidden action.")
        if self.mode == "not_found":
            raise exceptions.NotFound("Workspace not found.")
        if self.mode == "http404":
            raise Http404()
        if self.mode == "throttled":
            raise exceptions.Throttled(wait=12.2)
        if self.mode == "domain_error":
            raise DomainError(
                "Workspace must be ACTIVE.",
                code="WORKSPACE_NOT_ACTIVE",
                status_code=status.HTTP_403_FORBIDDEN,
                details={"workspace_status": "SANDBOX"},
            )
        if self.mode == "unhandled":
            raise RuntimeError("boom")
        return Response({})


def _call_wrapped(
    mode: str,
    headers: dict[str, str] | None = None,
    *,
    with_bearer_auth: bool = False,
) -> tuple[int, dict[str, Any], str]:
    factory = RequestFactory()
    request = factory.get("/test-endpoint/", headers=headers)
    view_kwargs: dict[str, Any] = {"mode": mode}
    if with_bearer_auth:
        view_kwargs["authentication_classes"] = (_DummyBearerAuthentication,)
    middleware = RequestIDMiddleware(_RaisingAPIView.as_view(**view_kwargs))
    response = middleware(request)
    if isinstance(response, Response):
        response.render()
    assert isinstance(response, HttpResponse)
    payload = json.loads(response.content.decode("utf-8"))
    return response.status_code, payload, response["X-Request-ID"]


def test_request_id_middleware_generates_and_validates_uuids() -> None:
    """Valid UUID X-Request-ID passes through; missing/invalid headers get fresh UUIDv4."""
    status_code, payload, header_id = _call_wrapped("ok")
    assert status_code == 200
    parsed = uuid.UUID(header_id)
    assert payload["request_id"] == str(parsed)
    assert payload["ctx_request_id"] == str(parsed)
    assert get_current_request_id() is None

    supplied = "8F14E45F-EAAB-4C1B-9A21-6C7F3B9210AA"
    _, payload_supplied, header_supplied = _call_wrapped("ok", {"X-Request-ID": supplied})
    assert header_supplied == supplied.lower()
    assert payload_supplied["request_id"] == supplied.lower()

    _, payload_invalid, header_invalid = _call_wrapped(
        "ok",
        {"X-Request-ID": "<script>not-a-uuid"},
    )
    assert header_invalid != "<script>not-a-uuid"
    uuid.UUID(header_invalid)
    assert payload_invalid["request_id"] == header_invalid


def test_request_id_contextvar_resets_after_exception() -> None:
    """ContextVar is cleared in `finally` even when downstream view raises."""

    def _boom(_request: HttpRequest) -> JsonResponse:
        raise ValueError("unexpected")

    middleware = RequestIDMiddleware(_boom)
    request = RequestFactory().get("/boom/")
    with pytest.raises(ValueError, match="unexpected"):
        middleware(request)
    assert get_current_request_id() is None


def test_exception_handler_validation_error() -> None:
    status_code, payload, header_id = _call_wrapped("validation")
    assert status_code == 400
    assert payload["code"] == "VALIDATION_ERROR"
    assert payload["message"] == "Request validation failed."
    assert "email" in payload["details"]
    assert payload["request_id"] == header_id


def test_exception_handler_auth_and_permission_errors() -> None:
    status_code, payload, header_id = _call_wrapped("auth_failed", with_bearer_auth=True)
    assert status_code == 401
    assert payload == {
        "code": "INVALID_API_KEY",
        "message": "Invalid API key.",
        "details": {},
        "request_id": header_id,
    }

    status_code, payload, header_id = _call_wrapped("permission_denied")
    assert status_code == 403
    assert payload["code"] == "PERMISSION_DENIED"
    assert payload["message"] == "Workspace is suspended or archived."
    assert payload["request_id"] == header_id

    status_code, payload, header_id = _call_wrapped("django_permission_denied")
    assert status_code == 403
    assert payload["code"] == "PERMISSION_DENIED"
    assert payload["request_id"] == header_id


def test_exception_handler_not_found_throttled_and_domain_error() -> None:
    status_code, payload, header_id = _call_wrapped("not_found")
    assert status_code == 404
    assert payload == {
        "code": "NOT_FOUND",
        "message": "Workspace not found.",
        "details": {},
        "request_id": header_id,
    }

    status_code, payload, header_id = _call_wrapped("http404")
    assert status_code == 404
    assert payload["code"] == "NOT_FOUND"
    assert payload["message"] == "Resource not found."

    status_code, payload, header_id = _call_wrapped("throttled")
    assert status_code == 429
    assert payload["code"] == "RATE_LIMIT_EXCEEDED"
    assert payload["details"] == {"retry_after_seconds": 13}
    assert payload["request_id"] == header_id

    status_code, payload, header_id = _call_wrapped("domain_error")
    assert status_code == 403
    assert payload == {
        "code": "WORKSPACE_NOT_ACTIVE",
        "message": "Workspace must be ACTIVE.",
        "details": {"workspace_status": "SANDBOX"},
        "request_id": header_id,
    }


@override_settings(DEBUG=True)
def test_exception_handler_unhandled_500_even_in_debug() -> None:
    """Unhandled exceptions emit canonical 500 JSON envelope even when DEBUG=True."""
    status_code, payload, header_id = _call_wrapped("unhandled")
    assert status_code == 500
    assert payload == {
        "code": "INTERNAL_ERROR",
        "message": "An unexpected error occurred.",
        "details": {},
        "request_id": header_id,
    }


@pytest.mark.django_db
def test_requests_over_2_5_mb_are_refused_outside_the_send_endpoints() -> None:
    from rest_framework.test import APIClient

    resp = APIClient().post(
        "/api/auth/login",
        data="{}",
        content_type="application/json",
        CONTENT_LENGTH=str(2_621_440 + 1),
    )

    assert resp.status_code == 413
    assert resp.json()["code"] == "REQUEST_TOO_LARGE"
    assert resp.json()["request_id"]
