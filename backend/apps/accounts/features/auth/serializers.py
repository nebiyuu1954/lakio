from __future__ import annotations

from typing import Any

from rest_framework import serializers


class UserMeSerializer(serializers.Serializer[Any]):
    """Read-only representation of the authenticated user."""

    id = serializers.UUIDField(read_only=True)
    email = serializers.EmailField(read_only=True)
    email_verified_at = serializers.DateTimeField(read_only=True, allow_null=True)
    terms_accepted_at = serializers.DateTimeField(read_only=True, allow_null=True)
    terms_version = serializers.CharField(read_only=True, allow_null=True)
    created_at = serializers.DateTimeField(read_only=True)


class CsrfTokenResponseSerializer(serializers.Serializer[Any]):
    """Response payload returning the CSRF cookie token for browser bootstrap."""

    csrf_token = serializers.CharField(read_only=True)


class MessageDetailSerializer(serializers.Serializer[Any]):
    """Standard status message response."""

    detail = serializers.CharField(read_only=True)


class RegisterSerializer(serializers.Serializer[dict[str, Any]]):
    """Input serializer for account registration."""

    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, trim_whitespace=False)


class RegisterResponseSerializer(serializers.Serializer[Any]):
    """Registration response returning instructions and created user metadata."""

    detail = serializers.CharField(read_only=True)
    user = UserMeSerializer(read_only=True)


class VerifyEmailSerializer(serializers.Serializer[dict[str, Any]]):
    """Input serializer for verifying a signed email token."""

    token = serializers.CharField()


class VerifyEmailResponseSerializer(serializers.Serializer[Any]):
    """Response returned after verifying an email address."""

    detail = serializers.CharField(read_only=True)
    email_verified_at = serializers.DateTimeField(read_only=True)


class VerifyEmailResendSerializer(serializers.Serializer[dict[str, Any]]):
    """Input serializer for requesting a new verification link."""

    email = serializers.EmailField()


class LoginSerializer(serializers.Serializer[dict[str, Any]]):
    """Input serializer for email/password dashboard login."""

    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, trim_whitespace=False)


class PasswordChangeSerializer(serializers.Serializer[dict[str, Any]]):
    """Input serializer for authenticated password change."""

    current_password = serializers.CharField(write_only=True, trim_whitespace=False)
    new_password = serializers.CharField(write_only=True, trim_whitespace=False)


class PasswordResetRequestSerializer(serializers.Serializer[dict[str, Any]]):
    """Input serializer for initiating password reset."""

    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer[dict[str, Any]]):
    """Input serializer for completing password reset with uid + single-use token."""

    uid = serializers.CharField()
    token = serializers.CharField()
    new_password = serializers.CharField(write_only=True, trim_whitespace=False)


class AccountDeleteSerializer(serializers.Serializer[dict[str, Any]]):
    """Input serializer for authenticated self-service account deletion."""

    current_password = serializers.CharField(write_only=True, trim_whitespace=False)
