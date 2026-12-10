"""`/v1/emails` endpoints on the API key plane (docs/features/mail/send-email.md)."""

from __future__ import annotations

from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.mail.features.sending import selectors, services
from apps.mail.features.sending.authentication import (
    HasApiKey,
    V1ApiKeyAuthentication,
    get_principal,
)
from apps.mail.features.sending.serializers import (
    MessageStatusSerializer,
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
            "`lk_live_` key with `sending_access` or `full_access` and an `ACTIVE` workspace."
        ),
        request=SendEmailSerializer,
        responses={
            202: SendEmailResponseSerializer,
            400: OpenApiResponse(response=ErrorEnvelopeSerializer, description="Validation error."),
            401: _UNAUTHORIZED,
            413: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="`REQUEST_TOO_LARGE`: over 3 MB, refused before reading.",
            ),
            403: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description=(
                    "`TEST_KEY_NOT_SUPPORTED_YET`, `INSUFFICIENT_SCOPE`, `WORKSPACE_DISABLED`, "
                    "`WORKSPACE_NOT_ACTIVE`, or `DOMAIN_NOT_VERIFIED`."
                ),
            ),
        },
    )
    def post(self, request: Request) -> Response:
        principal = get_principal(request)
        services.ensure_may_send(principal)
        services.ensure_request_size(request.META.get("CONTENT_LENGTH"))
        serializer = SendEmailSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        message = services.create_message(principal=principal, data=serializer.validated_data)
        return Response(
            SendEmailResponseSerializer(message).data,
            status=status.HTTP_202_ACCEPTED,
        )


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
