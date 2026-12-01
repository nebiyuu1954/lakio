from __future__ import annotations

from django.urls import URLPattern, URLResolver, path

from apps.accounts.features.auth.views import (
    CsrfCookieView,
    LoginView,
    LogoutView,
    MeView,
    PasswordChangeView,
    PasswordResetConfirmView,
    PasswordResetRequestView,
    RegisterView,
    VerifyEmailResendView,
    VerifyEmailView,
)

urlpatterns: list[URLPattern | URLResolver] = [
    path("csrf", CsrfCookieView.as_view(), name="auth-csrf"),
    path("register", RegisterView.as_view(), name="auth-register"),
    path("verify-email", VerifyEmailView.as_view(), name="auth-verify-email"),
    path("verify-email/resend", VerifyEmailResendView.as_view(), name="auth-verify-email-resend"),
    path("login", LoginView.as_view(), name="auth-login"),
    path("logout", LogoutView.as_view(), name="auth-logout"),
    path("me", MeView.as_view(), name="auth-me"),
    path("password/change", PasswordChangeView.as_view(), name="auth-password-change"),
    path("password-reset", PasswordResetRequestView.as_view(), name="auth-password-reset"),
    path(
        "password-reset/confirm",
        PasswordResetConfirmView.as_view(),
        name="auth-password-reset-confirm",
    ),
]
