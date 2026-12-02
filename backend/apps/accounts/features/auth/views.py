from __future__ import annotations

from django.contrib.auth import login, logout, update_session_auth_hash
from django.middleware.csrf import get_token
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import status
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.features.auth import services
from apps.accounts.features.auth.serializers import (
    AccountDeleteSerializer,
    CsrfTokenResponseSerializer,
    LoginSerializer,
    MessageDetailSerializer,
    PasswordChangeSerializer,
    PasswordResetConfirmSerializer,
    PasswordResetRequestSerializer,
    RegisterResponseSerializer,
    RegisterSerializer,
    UserMeSerializer,
    VerifyEmailResendSerializer,
    VerifyEmailResponseSerializer,
    VerifyEmailSerializer,
)
from apps.accounts.features.auth.throttles import (
    LoginEmailRateThrottle,
    LoginIPRateThrottle,
    PasswordResetConfirmIPRateThrottle,
    PasswordResetEmailRateThrottle,
    PasswordResetIPRateThrottle,
    RegisterIPRateThrottle,
    VerifyResendEmailRateThrottle,
    VerifyResendIPRateThrottle,
)
from apps.accounts.models import User
from core.exceptions import ErrorEnvelopeSerializer


@method_decorator(ensure_csrf_cookie, name="dispatch")
class CsrfCookieView(APIView):
    """Issue a CSRF cookie for browser clients prior to unsafe `/auth/*` requests."""

    authentication_classes = ()
    permission_classes = (AllowAny,)

    @extend_schema(
        tags=["Auth"],
        summary="Bootstrap CSRF cookie",
        description=(
            "Issues a `csrftoken` cookie (`HttpOnly=False`, `SameSite=Lax`) and returns it."
        ),
        responses={200: CsrfTokenResponseSerializer},
    )
    def get(self, request: Request) -> Response:
        token = get_token(request._request)
        return Response({"csrf_token": token}, status=status.HTTP_200_OK)


@method_decorator(csrf_protect, name="dispatch")
class RegisterView(APIView):
    """Register a user and send a signed email verification link."""

    authentication_classes = ()
    permission_classes = (AllowAny,)
    throttle_classes = (RegisterIPRateThrottle,)

    @extend_schema(
        tags=["Auth"],
        summary="Register account",
        description=(
            "Normalizes email to lowercase, validates password strength, stamps server-controlled "
            "`terms_version`, creates an unverified user, and emails a 1-hour verification link."
        ),
        request=RegisterSerializer,
        responses={
            201: RegisterResponseSerializer,
            400: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="Validation error (duplicate email or weak password).",
            ),
            403: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="CSRF verification failed.",
            ),
            429: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="Registration rate limit exceeded (5/hour per IP).",
            ),
        },
    )
    def post(self, request: Request) -> Response:
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = services.register_user(
            email=serializer.validated_data["email"],
            password=serializer.validated_data["password"],
        )
        return Response(
            {
                "detail": "Account created. Please check your email to verify your address.",
                "user": UserMeSerializer(user).data,
            },
            status=status.HTTP_201_CREATED,
        )


@method_decorator(csrf_protect, name="dispatch")
class VerifyEmailView(APIView):
    """Verify an account's email address from a signed verification token."""

    authentication_classes = ()
    permission_classes = (AllowAny,)

    @extend_schema(
        tags=["Auth"],
        summary="Verify email address",
        description=(
            "Validates a single-use HMAC-signed verification token and sets `email_verified_at`."
        ),
        request=VerifyEmailSerializer,
        responses={
            200: VerifyEmailResponseSerializer,
            400: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="Invalid, expired, or already-used verification token.",
            ),
            403: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="CSRF verification failed.",
            ),
        },
    )
    def post(self, request: Request) -> Response:
        serializer = VerifyEmailSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = services.verify_email_token(token=serializer.validated_data["token"])
        return Response(
            {
                "detail": "Email verified successfully.",
                "email_verified_at": user.email_verified_at,
            },
            status=status.HTTP_200_OK,
        )


@method_decorator(csrf_protect, name="dispatch")
class VerifyEmailResendView(APIView):
    """Resend an email verification link without leaking account existence."""

    authentication_classes = ()
    permission_classes = (AllowAny,)
    throttle_classes = (VerifyResendIPRateThrottle, VerifyResendEmailRateThrottle)

    @extend_schema(
        tags=["Auth"],
        summary="Resend verification email",
        description="Always returns `200 OK` without leaking whether an unverified account exists.",
        request=VerifyEmailResendSerializer,
        responses={
            200: MessageDetailSerializer,
            403: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="CSRF verification failed.",
            ),
            429: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="Resend rate limit exceeded (3/hour per IP and email).",
            ),
        },
    )
    def post(self, request: Request) -> Response:
        serializer = VerifyEmailResendSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        services.resend_verification_email(email=serializer.validated_data["email"])
        return Response(
            {
                "detail": (
                    "If an account exists and is unverified, a verification link has been sent."
                ),
            },
            status=status.HTTP_200_OK,
        )


@method_decorator(csrf_protect, name="dispatch")
class LoginView(APIView):
    """Authenticate an active, verified user and establish a server-side session."""

    authentication_classes = ()
    permission_classes = (AllowAny,)
    throttle_classes = (LoginIPRateThrottle, LoginEmailRateThrottle)

    @extend_schema(
        tags=["Auth"],
        summary="Sign in with email and password",
        description=(
            "Validates credentials first, enforces `email_verified_at is not None`, sets "
            "`sessionid` (`cached_db`), and rotates the `csrftoken` cookie."
        ),
        request=LoginSerializer,
        responses={
            200: UserMeSerializer,
            401: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="Invalid email or password.",
            ),
            403: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="Email not verified (`EMAIL_NOT_VERIFIED`) or CSRF failed.",
            ),
            429: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="Login rate limit exceeded (5/min per IP and email).",
            ),
        },
    )
    def post(self, request: Request) -> Response:
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = services.authenticate_user(
            request=request._request,
            email=serializer.validated_data["email"],
            password=serializer.validated_data["password"],
        )
        login(request._request, user)
        return Response(UserMeSerializer(user).data, status=status.HTTP_200_OK)


class LogoutView(APIView):
    """Destroy the active dashboard session immediately."""

    authentication_classes = (SessionAuthentication,)
    permission_classes = (IsAuthenticated,)

    @extend_schema(
        tags=["Auth"],
        summary="Sign out",
        description="Flushes the server-side session in Redis and PostgreSQL immediately.",
        request=None,
        responses={
            204: None,
            403: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="Unauthenticated or CSRF verification failed.",
            ),
        },
    )
    def post(self, request: Request) -> Response:
        logout(request._request)
        return Response(status=status.HTTP_204_NO_CONTENT)


class MeView(APIView):
    """Return or delete the currently authenticated dashboard user."""

    authentication_classes = (SessionAuthentication,)
    permission_classes = (IsAuthenticated,)

    @extend_schema(
        tags=["Auth"],
        summary="Get current user",
        responses={
            200: UserMeSerializer,
            403: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="Authentication credentials missing or invalid.",
            ),
        },
    )
    def get(self, request: Request) -> Response:
        return Response(UserMeSerializer(request.user).data, status=status.HTTP_200_OK)

    @extend_schema(
        tags=["Auth"],
        summary="Delete current user account",
        description=(
            "Requires `current_password`. Blocked with `409` while the caller owns any "
            "non-`ARCHIVED` workspace; preserves `AuditEvent` rows with `actor = NULL`."
        ),
        request=AccountDeleteSerializer,
        responses={
            204: None,
            400: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="Incorrect `current_password`.",
            ),
            403: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="Unauthenticated or CSRF verification failed.",
            ),
            409: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="Caller still owns active non-ARCHIVED workspaces.",
            ),
        },
    )
    def delete(self, request: Request) -> Response:
        serializer = AccountDeleteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        assert isinstance(request.user, User)
        services.delete_user_account(
            user=request.user,
            current_password=serializer.validated_data["current_password"],
        )
        logout(request._request)
        return Response(status=status.HTTP_204_NO_CONTENT)


class PasswordChangeView(APIView):
    """Change password for the signed-in user while keeping only the current session active."""

    authentication_classes = (SessionAuthentication,)
    permission_classes = (IsAuthenticated,)

    @extend_schema(
        tags=["Auth"],
        summary="Change password",
        description=(
            "Updates password and rotates session hash, keeping only the current session active."
        ),
        request=PasswordChangeSerializer,
        responses={
            200: MessageDetailSerializer,
            400: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="Incorrect current password or weak new password.",
            ),
            403: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="Unauthenticated or CSRF verification failed.",
            ),
        },
    )
    def post(self, request: Request) -> Response:
        serializer = PasswordChangeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        assert isinstance(request.user, User)
        services.change_user_password(
            user=request.user,
            current_password=serializer.validated_data["current_password"],
            new_password=serializer.validated_data["new_password"],
        )
        update_session_auth_hash(request._request, request.user)
        return Response(
            {"detail": "Password updated successfully."},
            status=status.HTTP_200_OK,
        )


@method_decorator(csrf_protect, name="dispatch")
class PasswordResetRequestView(APIView):
    """Send a password reset email without disclosing account existence."""

    authentication_classes = ()
    permission_classes = (AllowAny,)
    throttle_classes = (PasswordResetIPRateThrottle, PasswordResetEmailRateThrottle)

    @extend_schema(
        tags=["Auth"],
        summary="Request password reset",
        description=(
            "Non-enumerating reset trigger; emails `uid` + single-use token if active user matches."
        ),
        request=PasswordResetRequestSerializer,
        responses={
            200: MessageDetailSerializer,
            403: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="CSRF verification failed.",
            ),
            429: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="Reset rate limit exceeded (3/hour per IP and email).",
            ),
        },
    )
    def post(self, request: Request) -> Response:
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        services.request_password_reset(email=serializer.validated_data["email"])
        return Response(
            {"detail": "If an account exists for that email, a password reset link has been sent."},
            status=status.HTTP_200_OK,
        )


@method_decorator(csrf_protect, name="dispatch")
class PasswordResetConfirmView(APIView):
    """Complete a password reset and invalidate all active sessions."""

    authentication_classes = ()
    permission_classes = (AllowAny,)
    throttle_classes = (PasswordResetConfirmIPRateThrottle,)

    @extend_schema(
        tags=["Auth"],
        summary="Confirm password reset",
        description="Consumes `uid` + single-use token and invalidates all active sessions.",
        request=PasswordResetConfirmSerializer,
        responses={
            200: MessageDetailSerializer,
            400: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="Invalid/expired reset token or weak new password.",
            ),
            403: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="CSRF verification failed.",
            ),
            429: OpenApiResponse(
                response=ErrorEnvelopeSerializer,
                description="Reset confirm rate limit exceeded (5/hour per IP).",
            ),
        },
    )
    def post(self, request: Request) -> Response:
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        services.confirm_password_reset(
            uid=serializer.validated_data["uid"],
            token=serializer.validated_data["token"],
            new_password=serializer.validated_data["new_password"],
        )
        return Response(
            {"detail": "Password has been reset successfully."},
            status=status.HTTP_200_OK,
        )
