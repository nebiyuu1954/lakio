from __future__ import annotations

import logging
import math
import uuid
from typing import Any

from django.core.exceptions import PermissionDenied as DjangoPermissionDenied
from django.http import Http404, HttpRequest, JsonResponse
from rest_framework import exceptions, serializers, status
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler

from core.middleware import get_current_request_id

logger = logging.getLogger(__name__)


class ErrorEnvelopeSerializer(serializers.Serializer[Any]):
    """Canonical Lakio JSON error payload (`{code, message, details, request_id}`)."""

    code = serializers.CharField(read_only=True)
    message = serializers.CharField(read_only=True)
    details = serializers.DictField(read_only=True)
    request_id = serializers.UUIDField(read_only=True)


class DomainError(Exception):
    """Framework-agnostic business exception translated to the canonical error envelope."""

    default_code = "DOMAIN_ERROR"
    default_message = "The request could not be completed."
    status_code: int = status.HTTP_400_BAD_REQUEST

    def __init__(
        self,
        message: str | None = None,
        *,
        code: str | None = None,
        status_code: int | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        self.message = message or self.default_message
        self.code = code or self.default_code
        if status_code is not None:
            self.status_code = status_code
        self.details: dict[str, Any] = details if details is not None else {}
        super().__init__(self.message)


def _extract_request_id(context: dict[str, Any]) -> str:
    request = context.get("request")
    request_id = getattr(request, "request_id", None) if request is not None else None
    if isinstance(request_id, str) and request_id:
        return request_id
    return get_current_request_id() or str(uuid.uuid4())


def _normalize_validation_details(data: Any) -> dict[str, Any]:
    if isinstance(data, dict):
        return data
    if isinstance(data, list):
        return {"non_field_errors": data}
    return {"detail": data}


def _extract_error_code(exc: exceptions.APIException) -> str:
    codes = exc.get_codes()
    if isinstance(codes, str) and codes:
        return codes.upper()
    return str(exc.default_code).upper()


def _extract_message(exc: exceptions.APIException, data: Any) -> str:
    if isinstance(data, dict) and "detail" in data:
        return str(data["detail"])
    if isinstance(data, list) and data:
        return str(data[0])
    return str(exc.detail)


def custom_exception_handler(exc: Exception, context: dict[str, Any]) -> Response:
    """Normalize all DRF 4xx/5xx errors into `{code, message, details, request_id}`."""
    request_id = _extract_request_id(context)

    if isinstance(exc, DomainError):
        return Response(
            {
                "code": exc.code,
                "message": exc.message,
                "details": exc.details,
                "request_id": request_id,
            },
            status=exc.status_code,
        )

    response = drf_exception_handler(exc, context)
    if response is None:
        logger.exception(
            "Unhandled exception during API request [request_id=%s]",
            request_id,
            exc_info=exc,
        )
        return Response(
            {
                "code": "INTERNAL_ERROR",
                "message": "An unexpected error occurred.",
                "details": {},
                "request_id": request_id,
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    if isinstance(exc, exceptions.ValidationError):
        code = "VALIDATION_ERROR"
        message = "Request validation failed."
        details = _normalize_validation_details(response.data)
    elif isinstance(exc, Http404):
        code = "NOT_FOUND"
        raw_message = str(exc)
        message = (
            raw_message
            if raw_message and raw_message != "No matches the given query."
            else "Resource not found."
        )
        details = {}
    elif isinstance(exc, DjangoPermissionDenied):
        code = "PERMISSION_DENIED"
        message = str(exc) or "You do not have permission to perform this action."
        details = {}
    elif isinstance(exc, exceptions.Throttled):
        code = "RATE_LIMIT_EXCEEDED"
        message = _extract_message(exc, response.data)
        wait = getattr(exc, "wait", None)
        details = {"retry_after_seconds": math.ceil(wait)} if isinstance(wait, (int, float)) else {}
    elif isinstance(exc, exceptions.APIException):
        code = _extract_error_code(exc)
        message = _extract_message(exc, response.data)
        details = (
            {k: v for k, v in response.data.items() if k != "detail"}
            if isinstance(response.data, dict)
            else {}
        )
    else:
        code = "ERROR"
        message = "Request failed."
        details = {}

    response.data = {
        "code": code,
        "message": message,
        "details": details,
        "request_id": request_id,
    }
    return response


def csrf_failure_view(request: HttpRequest, reason: str = "") -> JsonResponse:
    """Return canonical JSON 403 when Django CSRF protection rejects a request."""
    del reason  # Avoid leaking internal CSRF validation details to clients.
    request_id = getattr(request, "request_id", None)
    if not isinstance(request_id, str) or not request_id:
        request_id = get_current_request_id() or str(uuid.uuid4())
    return JsonResponse(
        {
            "code": "CSRF_FAILED",
            "message": "CSRF verification failed.",
            "details": {},
            "request_id": request_id,
        },
        status=status.HTTP_403_FORBIDDEN,
    )
