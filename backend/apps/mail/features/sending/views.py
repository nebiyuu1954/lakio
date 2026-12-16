"""`/v1/emails` endpoints on the API key plane (docs/features/mail/send-email.md)."""

from __future__ import annotations

import uuid
from typing import Any

from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema
from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.mail.features.sending import idempotency, selectors, services
from apps.mail.features.sending.authentication import (
    HasApiKey,
    V1ApiKeyAuthentication,
    get_principal,
)
from apps.mail.features.sending.serializers import (
    MessageStatusSerializer,
    SendBatchResponseSerializer,
    SendBatchSerializer,
    SendEmailResponseSerializer,
    SendEmailSerializer,
)
from core.exceptions import ErrorEnvelopeSerializer

_UNAUTHORIZED = OpenApiResponse(
    response=ErrorEnvelopeSerializer,
    description="Missing, unknown, revoked, or expired API key (`INVALID_API_KEY`).",
)


class EmailSendView(APIView):
    """Accept one email for sending."""

    authentication_classes = (V1ApiKeyAuthentication,)
    permission_classes = (HasApiKey,)

    @extend_schema(
        tags=["Emails"],
        summary="Send an email",
        description=(
            "Checks and saves one email, then answers at once; a background worker sends "
            "it. `202` means accepted, not delivered: poll `GET /v1/emails/{id}`. Needs an "
            "`lk_live_` key with `sending_access` or `full_access` and an `ACTIVE` workspace. "
            "Send an `Idempotency-Key` to make retries safe: a retry with the same key and "
            "body within 24 hours returns the first answer (header `Idempotent-Replayed: "
            "true`) and sends nothing."
        ),
        parameters=[
            OpenApiParameter(
                name=idempotency.HEADER,
                type=OpenApiTypes.STR,
                location=OpenApiParameter.HEADER,
                required=False,
                description="1-255 printable ASCII characters, unique per email.",
            )
        ],
        request=SendEmailSerializer,
        responses={
            202: SendEmailResponseSerializer,
            400: OpenApiResponse(response=ErrorEnvelopeSerializer, description="Validation error."),
            401: _UNAUTHORIZED,
            413: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="`REQUEST_TOO_LARGE`: over 18 MB, refused before reading.",
            ),
            403: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description=(
                    "`TEST_KEY_NOT_SUPPORTED_YET`, `INSUFFICIENT_SCOPE`, `WORKSPACE_DISABLED`, "
                    "`WORKSPACE_NOT_ACTIVE`, or `DOMAIN_NOT_VERIFIED`."
                ),
            ),
            409: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description=(
                    "`IDEMPOTENCY_REQUEST_IN_PROGRESS`: a request with this key is still "
                    "being processed; retry shortly."
                ),
            ),
            422: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description=(
                    "`IDEMPOTENCY_KEY_MISMATCH`: the key was used for a different request."
                ),
            ),
            503: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description=(
                    "`STORAGE_UNAVAILABLE`: attachments could not be stored; nothing was "
                    "saved or sent. Retry."
                ),
            ),
        },
    )
    def post(self, request: Request) -> Response:
        principal = get_principal(request)
        services.ensure_may_send(principal)
        services.ensure_request_size(request.META.get("CONTENT_LENGTH"))
        key = idempotency.read_key(request.headers)
        serializer = SendEmailSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        def perform() -> tuple[int, dict[str, Any], uuid.UUID]:
            message = services.create_message(principal=principal, data=serializer.validated_data)
            return (
                status.HTTP_202_ACCEPTED,
                dict(SendEmailResponseSerializer(message).data),
                (message.id),
            )

        if key is None:
            status_code, body, _ = perform()
            return Response(body, status=status_code)

        outcome = idempotency.run_once(
            workspace_id=principal.workspace_id,
            key=key,
            request_fingerprint=idempotency.fingerprint(
                method=request.method or "POST", path=request.path, data=request.data
            ),
            perform=perform,
        )
        headers = {idempotency.REPLAYED_HEADER: "true"} if outcome.replayed else None
        return Response(outcome.body, status=outcome.status_code, headers=headers)


class EmailBatchView(APIView):
    """Accept up to 100 emails in one request, all or nothing (EM-10)."""

    authentication_classes = (V1ApiKeyAuthentication,)
    permission_classes = (HasApiKey,)

    @extend_schema(
        tags=["Emails"],
        summary="Send a batch of emails",
        description=(
            "Checks every email first, then saves all of them, or none: one problem in any "
            "email refuses the whole batch, and the error names each problem by the email's "
            "position (0-based). Each email follows the single-send rules; up to 100 emails "
            "and 10 MB per request. `202` lists each email's id in the order sent. One "
            "`Idempotency-Key` covers the whole batch."
        ),
        parameters=[
            OpenApiParameter(
                name=idempotency.HEADER,
                type=OpenApiTypes.STR,
                location=OpenApiParameter.HEADER,
                required=False,
                description="1-255 printable ASCII characters, unique per batch.",
            )
        ],
        request=SendBatchSerializer,
        responses={
            202: SendBatchResponseSerializer,
            400: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="Validation error; `details.emails` names each email by position.",
            ),
            401: _UNAUTHORIZED,
            403: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description=(
                    "`TEST_KEY_NOT_SUPPORTED_YET`, `INSUFFICIENT_SCOPE`, `WORKSPACE_DISABLED`, "
                    "`WORKSPACE_NOT_ACTIVE`, or `DOMAIN_NOT_VERIFIED` (positions in "
                    "`details.emails`)."
                ),
            ),
            409: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="`IDEMPOTENCY_REQUEST_IN_PROGRESS`.",
            ),
            413: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="`REQUEST_TOO_LARGE`: over 10 MB, refused before reading.",
            ),
            422: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description=(
                    "`RECIPIENT_SUPPRESSED` (each blocked address with its email's position) "
                    "or `IDEMPOTENCY_KEY_MISMATCH`."
                ),
            ),
        },
    )
    def post(self, request: Request) -> Response:
        principal = get_principal(request)
        services.ensure_may_send(principal)
        services.ensure_request_size(
            request.META.get("CONTENT_LENGTH"), limit=services.MAX_BATCH_REQUEST_BYTES
        )
        key = idempotency.read_key(request.headers)
        serializer = SendBatchSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        def perform() -> tuple[int, dict[str, Any], uuid.UUID | None]:
            messages = services.create_messages(
                principal=principal, items=serializer.validated_data["emails"]
            )
            body = {"data": [dict(SendEmailResponseSerializer(m).data) for m in messages]}
            return status.HTTP_202_ACCEPTED, body, None

        if key is None:
            status_code, body, _ = perform()
            return Response(body, status=status_code)

        outcome = idempotency.run_once(
            workspace_id=principal.workspace_id,
            key=key,
            request_fingerprint=idempotency.fingerprint(
                method=request.method or "POST", path=request.path, data=request.data
            ),
            perform=perform,
        )
        headers = {idempotency.REPLAYED_HEADER: "true"} if outcome.replayed else None
        return Response(outcome.body, status=outcome.status_code, headers=headers)


class EmailDetailView(APIView):
    """Show one email's status."""

    authentication_classes = (V1ApiKeyAuthentication,)
    permission_classes = (HasApiKey,)

    @extend_schema(
        tags=["Emails"],
        summary="Get an email's status",
        description="Returns the email's metadata and status. The body is never returned.",
        responses={
            200: MessageStatusSerializer,
            401: _UNAUTHORIZED,
            403: OpenApiResponse(
                response=ErrorEnvelopeSerializer, description="`TEST_KEY_NOT_SUPPORTED_YET`."
            ),
            404: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="Unknown id, or an email of another workspace.",
            ),
        },
    )
    def get(self, request: Request, message_id: str) -> Response:
        principal = get_principal(request)
        services.ensure_key_may_use_v1_emails(principal)
        message = selectors.get_message(workspace_id=principal.workspace_id, message_id=message_id)
        return Response(MessageStatusSerializer(message).data, status=status.HTTP_200_OK)
