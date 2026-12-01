from __future__ import annotations

from django.contrib.auth import login, logout, update_session_auth_hash
from django.middleware.csrf import get_token
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.features.auth import services
from apps.accounts.features.auth.serializers import (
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


@method_decorator(ensure_csrf_cookie, name="dispatch")
class CsrfCookieView(APIView):
    """Issue a CSRF cookie for browser clients prior to unsafe `/auth/*` requests."""

    authentication_classes = ()
    permission_classes = (AllowAny,)

    @extend_schema(
        tags=["Auth"],
        summary="Bootstrap CSRF cookie",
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
        request=RegisterSerializer,
        responses={201: RegisterResponseSerializer},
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
        request=VerifyEmailSerializer,
        responses={200: VerifyEmailResponseSerializer},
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
        request=VerifyEmailResendSerializer,
        responses={200: MessageDetailSerializer},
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
        request=LoginSerializer,
        responses={200: UserMeSerializer},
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
        request=None,
        responses={204: None},
    )
    def post(self, request: Request) -> Response:
        logout(request._request)
        return Response(status=status.HTTP_204_NO_CONTENT)


class MeView(APIView):
    """Return the currently authenticated dashboard user."""

    authentication_classes = (SessionAuthentication,)
    permission_classes = (IsAuthenticated,)

    @extend_schema(
        tags=["Auth"],
        summary="Get current user",
        responses={200: UserMeSerializer},
    )
    def get(self, request: Request) -> Response:
        return Response(UserMeSerializer(request.user).data, status=status.HTTP_200_OK)


class PasswordChangeView(APIView):
    """Change password for the signed-in user while keeping only the current session active."""

    authentication_classes = (SessionAuthentication,)
    permission_classes = (IsAuthenticated,)

    @extend_schema(
        tags=["Auth"],
        summary="Change password",
        request=PasswordChangeSerializer,
        responses={200: MessageDetailSerializer},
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
        request=PasswordResetRequestSerializer,
        responses={200: MessageDetailSerializer},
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
        request=PasswordResetConfirmSerializer,
        responses={200: MessageDetailSerializer},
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
