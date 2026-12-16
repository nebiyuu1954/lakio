from __future__ import annotations

import uuid
from collections.abc import Callable
from contextvars import ContextVar

from django.conf import settings
from django.http import HttpRequest, HttpResponseBase, JsonResponse

_request_id_ctx: ContextVar[str | None] = ContextVar("lakio_request_id", default=None)


def get_current_request_id() -> str | None:
    """Return the correlation ID for the active request context, if available."""
    return _request_id_ctx.get()


def resolve_request_id(raw_value: str | None) -> str:
    """Reuse a valid UUID `X-Request-ID` header or generate a fresh UUIDv4 string."""
    if raw_value:
        try:
            return str(uuid.UUID(raw_value.strip()))
        except ValueError:
            pass
    return str(uuid.uuid4())


class RequestIDMiddleware:
    """Attach a UUID `request_id` to `request`, contextvars, and `X-Request-ID` headers."""

    header_name = "HTTP_X_REQUEST_ID"
    response_header = "X-Request-ID"

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponseBase]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponseBase:
        request_id = resolve_request_id(request.META.get(self.header_name))
        request.request_id = request_id  # type: ignore[attr-defined]
        token = _request_id_ctx.set(request_id)
        try:
            response = self.get_response(request)
        finally:
            _request_id_ctx.reset(token)
        response[self.response_header] = request_id
        return response


class RequestSizeLimitMiddleware:
    """Refuse oversized requests before anything reads them (ADR-0027).

    Django's own cap (`DATA_UPLOAD_MAX_MEMORY_SIZE`) is raised to the largest request
    Lakio accepts, a single send with attachments. Every other path keeps the old,
    smaller cap here. The send endpoints apply their own exact limits.
    """

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponseBase]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponseBase:
        try:
            size = int(request.META.get("CONTENT_LENGTH") or 0)
        except ValueError:
            size = 0
        large_allowed = any(
            request.path.startswith(prefix) for prefix in settings.LARGE_REQUEST_PATHS
        )
        if size > settings.DEFAULT_REQUEST_MAX_BYTES and not large_allowed:
            request_id = getattr(request, "request_id", None) or str(uuid.uuid4())
            return JsonResponse(
                {
                    "code": "REQUEST_TOO_LARGE",
                    "message": "The request is too large.",
                    "details": {},
                    "request_id": request_id,
                },
                status=413,
            )
        return self.get_response(request)
