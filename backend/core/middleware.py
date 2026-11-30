from __future__ import annotations

import uuid
from collections.abc import Callable
from contextvars import ContextVar

from django.http import HttpRequest, HttpResponseBase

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
