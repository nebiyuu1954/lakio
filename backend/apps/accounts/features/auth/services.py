from __future__ import annotations

import uuid

from django.conf import settings
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import ValidationError as DjangoValidationError
from django.core.mail import send_mail
from django.core.signing import BadSignature, SignatureExpired, TimestampSigner
from django.db import IntegrityError, transaction
from django.http import HttpRequest
from django.utils import timezone
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from rest_framework import status

from apps.accounts.models import User, Workspace, WorkspaceMembership
from apps.accounts.models.user import UserManager
from core.exceptions import DomainError

EMAIL_VERIFY_SALT = "lakio.email_verify"


class InvalidCredentialsError(DomainError):
    """Raised when login credentials do not match an active account."""

    default_code = "INVALID_CREDENTIALS"
    default_message = "Invalid email or password."
    status_code = status.HTTP_401_UNAUTHORIZED


class EmailNotVerifiedError(DomainError):
    """Raised when an unverified account attempts login under verify-first policy."""

    default_code = "EMAIL_NOT_VERIFIED"
    default_message = "Please verify your email address before signing in."
    status_code = status.HTTP_403_FORBIDDEN


class InvalidVerificationTokenError(DomainError):
    """Raised when an email verification token is invalid, expired, or already used."""

    default_code = "INVALID_VERIFICATION_TOKEN"
    default_message = "Verification link is invalid or has expired."
    status_code = status.HTTP_400_BAD_REQUEST


class InvalidResetTokenError(DomainError):
    """Raised when a password reset uid/token pair is invalid or expired."""

    default_code = "INVALID_RESET_TOKEN"
    default_message = "Password reset link is invalid or has expired."
    status_code = status.HTTP_400_BAD_REQUEST


class OwnerOfActiveWorkspacesError(DomainError):
    """Raised when a user tries to delete their account while owning non-archived workspaces."""

    default_code = "OWNER_OF_ACTIVE_WORKSPACES"
    default_message = (
        "Transfer ownership or archive your active workspaces before deleting your account."
    )
    status_code = status.HTTP_409_CONFLICT


class DuplicateEmailError(DomainError):
    """Raised when registration targets an already-registered email address."""

    default_code = "VALIDATION_ERROR"
    default_message = "Request validation failed."
    status_code = status.HTTP_400_BAD_REQUEST

    def __init__(self) -> None:
        super().__init__(
            self.default_message,
            code=self.default_code,
            status_code=self.status_code,
            details={"email": ["A user with this email already exists."]},
        )


def _validate_user_password(
    password: str,
    *,
    field_name: str,
    user: User | None = None,
) -> None:
    try:
        validate_password(password, user=user)
    except DjangoValidationError as exc:
        raise DomainError(
            "Request validation failed.",
            code="VALIDATION_ERROR",
            status_code=status.HTTP_400_BAD_REQUEST,
            details={field_name: list(exc.messages)},
        ) from exc


def build_verification_token(user: User) -> str:
    """Create a time-limited HMAC-signed verification token bound to user ID and email."""
    signer = TimestampSigner(salt=EMAIL_VERIFY_SALT)
    return signer.sign_object({"uid": str(user.id), "email": user.email})


def _send_verification_email(user: User) -> None:
    token = build_verification_token(user)
    base_url = settings.FRONTEND_URL.rstrip("/")
    verification_url = f"{base_url}/verify-email?token={token}"
    send_mail(
        subject="Verify your Lakio email address",
        message=(
            "Welcome to Lakio.\n\n"
            f"Verify your email address using this link:\n{verification_url}\n\n"
            f"Token: {token}\n"
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False,
    )


def _send_password_reset_email(user: User) -> None:
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)
    base_url = settings.FRONTEND_URL.rstrip("/")
    reset_url = f"{base_url}/reset-password?uid={uid}&token={token}"
    send_mail(
        subject="Reset your Lakio password",
        message=(
            "We received a request to reset your Lakio password.\n\n"
            f"Reset your password using this link:\n{reset_url}\n\n"
            f"UID: {uid}\nToken: {token}\n"
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False,
    )


def register_user(*, email: str, password: str) -> User:
    """Create a new user with lowercase email, server-stamped terms, and verification email."""
    normalized_email = UserManager.normalize_email(email)
    if User.objects.filter(email=normalized_email).exists():
        raise DuplicateEmailError()

    candidate = User(email=normalized_email)
    _validate_user_password(password, field_name="password", user=candidate)

    terms_version = settings.CURRENT_TERMS_VERSION or None
    terms_accepted_at = timezone.now() if terms_version else None

    try:
        with transaction.atomic():
            user = User.objects.create_user(
                email=normalized_email,
                password=password,
                terms_accepted_at=terms_accepted_at,
                terms_version=terms_version,
            )
    except IntegrityError as exc:
        raise DuplicateEmailError() from exc

    _send_verification_email(user)
    return user


def verify_email_token(*, token: str) -> User:
    """Validate a signed verification token once and stamp `email_verified_at`."""
    signer = TimestampSigner(salt=EMAIL_VERIFY_SALT)
    try:
        payload = signer.unsign_object(
            token,
            max_age=settings.EMAIL_VERIFICATION_TOKEN_TTL_SECONDS,
        )
    except (BadSignature, SignatureExpired, TypeError, ValueError) as exc:
        raise InvalidVerificationTokenError() from exc

    if not isinstance(payload, dict):
        raise InvalidVerificationTokenError()

    raw_uid = payload.get("uid")
    raw_email = payload.get("email")
    if not isinstance(raw_uid, str) or not isinstance(raw_email, str):
        raise InvalidVerificationTokenError()

    try:
        user_id = uuid.UUID(raw_uid)
    except ValueError as exc:
        raise InvalidVerificationTokenError() from exc

    normalized_email = UserManager.normalize_email(raw_email)
    with transaction.atomic():
        user = (
            User.objects.select_for_update()
            .filter(
                id=user_id,
                email=normalized_email,
                is_active=True,
            )
            .first()
        )
        if user is None or user.email_verified_at is not None:
            raise InvalidVerificationTokenError()

        user.email_verified_at = timezone.now()
        user.save(update_fields=["email_verified_at", "updated_at"])

    return user


def resend_verification_email(*, email: str) -> None:
    """Resend verification email silently when an active unverified user matches."""
    normalized_email = UserManager.normalize_email(email)
    user = User.objects.filter(
        email=normalized_email,
        is_active=True,
        email_verified_at__isnull=True,
    ).first()
    if user is not None:
        _send_verification_email(user)


def authenticate_user(*, request: HttpRequest, email: str, password: str) -> User:
    """Authenticate an active, verified user by normalized lowercase email."""
    normalized_email = UserManager.normalize_email(email)
    user = authenticate(request, username=normalized_email, password=password)
    if not isinstance(user, User):
        raise InvalidCredentialsError()

    if settings.EMAIL_VERIFICATION_REQUIRED and user.email_verified_at is None:
        raise EmailNotVerifiedError()

    return user


def change_user_password(*, user: User, current_password: str, new_password: str) -> None:
    """Verify current password, validate new password, and persist updated hash."""
    if not user.check_password(current_password):
        raise DomainError(
            "Request validation failed.",
            code="VALIDATION_ERROR",
            status_code=status.HTTP_400_BAD_REQUEST,
            details={"current_password": ["Current password is incorrect."]},
        )

    _validate_user_password(new_password, field_name="new_password", user=user)
    user.set_password(new_password)
    user.save(update_fields=["password", "updated_at"])


def request_password_reset(*, email: str) -> None:
    """Send a single-use password reset link silently if an active account exists."""
    normalized_email = UserManager.normalize_email(email)
    user = User.objects.filter(email=normalized_email, is_active=True).first()
    if user is not None:
        _send_password_reset_email(user)


def confirm_password_reset(*, uid: str, token: str, new_password: str) -> None:
    """Validate uid + single-use token and replace password, invalidating all sessions."""
    try:
        user_id = uuid.UUID(force_str(urlsafe_base64_decode(uid)))
    except (TypeError, ValueError, OverflowError, UnicodeDecodeError) as exc:
        raise InvalidResetTokenError() from exc

    user = User.objects.filter(pk=user_id, is_active=True).first()
    if user is None or not default_token_generator.check_token(user, token):
        raise InvalidResetTokenError()

    _validate_user_password(new_password, field_name="new_password", user=user)
    user.set_password(new_password)
    user.save(update_fields=["password", "updated_at"])


def delete_user_account(*, user: User, current_password: str) -> None:
    """Delete a user account unless they still own non-ARCHIVED workspaces."""
    if not user.check_password(current_password):
        raise DomainError(
            "Request validation failed.",
            code="VALIDATION_ERROR",
            status_code=status.HTTP_400_BAD_REQUEST,
            details={"current_password": ["Current password is incorrect."]},
        )

    with transaction.atomic():
        locked_user = User.objects.select_for_update().get(pk=user.pk)
        blocking_workspace_ids = list(
            WorkspaceMembership.objects.filter(
                user=locked_user,
                role=WorkspaceMembership.Role.OWNER,
            )
            .exclude(workspace__status=Workspace.Status.ARCHIVED)
            .values_list("workspace_id", flat=True)
        )
        if blocking_workspace_ids:
            raise OwnerOfActiveWorkspacesError(
                details={"workspace_ids": [str(wid) for wid in blocking_workspace_ids]},
            )
        locked_user.delete()
