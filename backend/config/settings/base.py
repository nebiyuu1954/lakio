from __future__ import annotations

from pathlib import Path
from typing import Any

import environ
from celery.schedules import crontab
from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent.parent
REPO_ROOT = BASE_DIR.parent

env = environ.Env()
if (REPO_ROOT / ".env").is_file():
    environ.Env.read_env(REPO_ROOT / ".env")

SECRET_KEY: str = env.str(
    "DJANGO_SECRET_KEY",
    default="django-insecure-lakio-local-dev-key-change-me",
)

DEBUG: bool = env.bool("DJANGO_DEBUG", default=False)
ENABLE_API_DOCS: bool = env.bool("ENABLE_API_DOCS", default=DEBUG)

ALLOWED_HOSTS: list[str] = env.list("DJANGO_ALLOWED_HOSTS", default=[])

INSTALLED_APPS: list[str] = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "django_filters",
    "drf_spectacular",
    "apps.accounts",
    "apps.mail",
    "apps.billing",
]

MIDDLEWARE: list[str] = [
    "core.middleware.RequestIDMiddleware",
    "core.middleware.RequestSizeLimitMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES: list[dict[str, Any]] = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

DATABASES: dict[str, dict[str, Any]] = {
    "default": env.db(
        "DATABASE_URL",
        default="postgres://lakio:lakio@localhost:5432/lakio",
    ),
}

CACHES: dict[str, dict[str, Any]] = {
    "default": {
        "BACKEND": "django.core.cache.backends.redis.RedisCache",
        "LOCATION": env.str("REDIS_URL", default="redis://localhost:6379/0"),
    },
}

AUTH_PASSWORD_VALIDATORS: list[dict[str, str]] = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
AUTH_USER_MODEL = "accounts.User"

# Session & CSRF defaults per ADR-0002
SESSION_ENGINE = "django.contrib.sessions.backends.cached_db"
SESSION_COOKIE_AGE = 60 * 60 * 24 * 7
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_HTTPONLY = False
CSRF_COOKIE_SAMESITE = "Lax"
CSRF_FAILURE_VIEW = "core.exceptions.csrf_failure_view"

# Auth & onboarding defaults
EMAIL_VERIFICATION_REQUIRED: bool = env.bool("EMAIL_VERIFICATION_REQUIRED", default=True)
EMAIL_VERIFICATION_TOKEN_TTL_SECONDS = 3600
PASSWORD_RESET_TIMEOUT = 3600
INVITATION_TTL_DAYS: int = env.int("INVITATION_TTL_DAYS", default=7)
CURRENT_TERMS_VERSION: str | None = env.str("CURRENT_TERMS_VERSION", default="2026-11")
FRONTEND_URL: str = env.str("FRONTEND_URL", default="http://localhost:3000")
DEFAULT_FROM_EMAIL: str = env.str("DEFAULT_FROM_EMAIL", default="Lakio <no-reply@lakio.et>")

# Versioned HMAC peppers (ADR-0007 — used for invitation tokens & API keys)
CURRENT_PEPPER_VERSION: int = env.int("CURRENT_PEPPER_VERSION", default=1)
SERVER_PEPPERS: dict[int, bytes] = {
    1: env.str("SERVER_PEPPER_V1", default="change-me-to-a-random-64-char-hex-secret").encode(
        "utf-8"
    ),
}
for _pepper_version in range(2, 10):
    _pepper_val = env.str(f"SERVER_PEPPER_V{_pepper_version}", default="")
    if _pepper_val:
        SERVER_PEPPERS[_pepper_version] = _pepper_val.encode("utf-8")

# DRF & OpenAPI defaults per ADR-0004
REST_FRAMEWORK: dict[str, Any] = {
    "EXCEPTION_HANDLER": "core.exceptions.custom_exception_handler",
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_FILTER_BACKENDS": [
        "django_filters.rest_framework.DjangoFilterBackend",
    ],
    "DEFAULT_RENDERER_CLASSES": [
        "rest_framework.renderers.JSONRenderer",
    ],
    "DEFAULT_THROTTLE_RATES": {
        "auth_login_ip": "5/min",
        "auth_login_email": "5/min",
        "auth_register": "5/hour",
        "auth_password_reset_ip": "3/hour",
        "auth_password_reset_email": "3/hour",
        "auth_password_reset_confirm": "5/hour",
        "auth_verify_resend_ip": "3/hour",
        "auth_verify_resend_email": "3/hour",
    },
}

SPECTACULAR_SETTINGS: dict[str, Any] = {
    "TITLE": "Lakio API",
    # Several models have a `status`; give the domain states their own schema name.
    "ENUM_NAME_OVERRIDES": {
        "DomainStatusEnum": "apps.mail.models.domain.Domain.Status",
        "StatusEnum": "apps.mail.models.message.Message.Status",
    },
    "DESCRIPTION": (
        "Email delivery, made simple.\n\n"
        "### Authentication & CSRF\n"
        "- Dashboard routes (`/auth/*`, `/workspaces/*`, `/invitations/*`) use Django "
        "`sessionid` cookies paired with double-submit CSRF (`X-CSRFToken` header matching "
        "`csrftoken` cookie).\n"
        "- In local Swagger UI (`Try it out`), visiting `/api/docs/` sets `csrftoken` and the "
        "request interceptor automatically injects the live `X-CSRFToken` cookie even after login "
        "or logout rotates it.\n\n"
        "### Standard Error Envelope\n"
        "All `4xx`/`5xx` errors return `{code, message, details, request_id}`."
    ),
    "VERSION": "0.1.0",
    "SERVE_INCLUDE_SCHEMA": False,
    # Dashboard routes live under /api/ and the developer API under /v1/; strip either
    # so operation ids stay short and stable (for example `auth_login_create`).
    "SCHEMA_PATH_PREFIX": r"/(api|v1)/",
    "TAGS": [
        {
            "name": "Auth",
            "description": "Human dashboard authentication, sessions & account lifecycle.",
        },
        {
            "name": "Workspaces",
            "description": "Multi-tenant workspaces, members, roles & ownership.",
        },
        {"name": "Invitations", "description": "Hashed single-use email team invitations."},
        {
            "name": "Emails",
            "description": "Developer API (`/v1`): send an email and check its status.",
        },
        {
            "name": "Audit",
            "description": "Immutable workspace security and compliance audit trail.",
        },
    ],
    "SWAGGER_UI_SETTINGS": """{
        "deepLinking": true,
        "persistAuthorization": true,
        "docExpansion": "list",
        "filter": true,
        "withCredentials": true,
        "requestInterceptor": (req) => {
            if (!["GET", "HEAD", "OPTIONS", undefined].includes(req.method)) {
                const match = document.cookie.match(/(?:^|;\\s*)csrftoken=([^;]+)/);
                if (match && !req.headers["X-CSRFToken"] && !req.headers["x-csrftoken"]) {
                    req.headers["X-CSRFToken"] = decodeURIComponent(match[1]);
                }
            }
            return req;
        }
    }""",
}

# Celery configuration per ADR-0006
CELERY_BROKER_URL: str = env.str("CELERY_BROKER_URL", default="redis://localhost:6379/1")
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = TIME_ZONE
CELERY_TASK_ACKS_LATE = True
# A worker that dies mid-task hands the job back to the queue (ADR-0006 crash safety).
CELERY_TASK_REJECT_ON_WORKER_LOST = True
CELERY_TASK_ALWAYS_EAGER = False
# Three queues (ADR-0006, WK-1): `send` for outgoing mail, `feedback` for SES events,
# `maintenance` for sweeps. Anything without its own route lands on `maintenance`.
CELERY_TASK_DEFAULT_QUEUE = "maintenance"
CELERY_TASK_ROUTES: dict[str, dict[str, str]] = {
    "mail.send_message": {"queue": "send"},
    "mail.process_ses_report": {"queue": "feedback"},
}
# With late acknowledgement, take one job at a time so a crash re-queues at most one.
CELERY_WORKER_PREFETCH_MULTIPLIER = 1
# Periodic jobs run by Celery beat (ADR-0006). Each lands on `maintenance`.
CELERY_BEAT_SCHEDULE: dict[str, dict[str, Any]] = {
    # Ask SES about domains still waiting for their DNS records (ADR-0018, DM-7).
    "check-pending-domains": {"task": "mail.check_pending_domains", "schedule": 600.0},
    # Maintenance sweeps (ADR-0025): self-healing every minute, tidying hourly and daily.
    "sweep-stuck-queued": {"task": "mail.sweep_stuck_queued", "schedule": 60.0},
    "sweep-stuck-sending": {"task": "mail.sweep_stuck_sending", "schedule": 60.0},
    "sweep-unprocessed-reports": {"task": "mail.sweep_unprocessed_reports", "schedule": 60.0},
    "sweep-expired-idempotency-keys": {
        "task": "mail.sweep_expired_idempotency_keys",
        "schedule": 3600.0,
    },
    "sweep-retention": {"task": "mail.sweep_retention", "schedule": crontab(hour=2, minute=30)},
}

# Outgoing customer email (IN-8). "ses" sends through Amazon SES; "mailpit" sends to the
# local catch-all inbox. Only local development may use "mailpit"; prod.py refuses it.
# At DEBUG level the AWS and HTTP libraries log whole requests, including recipients
# and email bodies. Pin them to WARNING so they never write customer content to logs.
LOGGING: dict[str, Any] = {
    "version": 1,
    "disable_existing_loggers": False,
    "loggers": {
        "boto3": {"level": "WARNING"},
        "botocore": {"level": "WARNING"},
        "urllib3": {"level": "WARNING"},
    },
}

MAIL_TRANSPORTS = ("ses", "mailpit")


def read_mail_transport(default: str) -> str:
    """Read MAIL_TRANSPORT from the environment and refuse unknown values."""
    value: str = env.str("MAIL_TRANSPORT", default=default)
    if value not in MAIL_TRANSPORTS:
        raise ImproperlyConfigured(
            f"MAIL_TRANSPORT must be one of {MAIL_TRANSPORTS}, not {value!r}."
        )
    return value


MAIL_TRANSPORT: str = read_mail_transport(default="ses")
MAILPIT_SMTP_HOST: str = env.str("MAILPIT_SMTP_HOST", default="localhost")
MAILPIT_SMTP_PORT: int = env.int("MAILPIT_SMTP_PORT", default=1025)
AWS_SES_REGION: str = env.str("AWS_SES_REGION", default="us-east-2")
# SES configuration set whose event destination publishes delivery reports to SNS
# (docs/features/mail/ses-feedback.md). Empty: sends carry none and no reports arrive.
AWS_SES_CONFIGURATION_SET: str = env.str("AWS_SES_CONFIGURATION_SET", default="")
# Used only when Amazon cannot be asked for the account's send rate (WK-2, ADR-0026).
# Amazon's starting limit is 1 recipient per second.
AWS_SES_SEND_RATE_FALLBACK: float = env.float("AWS_SES_SEND_RATE_FALLBACK", default=1.0)
# The only SNS topics whose reports Lakio believes (ADR-0022). Empty: every report is refused.
AWS_SNS_TOPIC_ARNS: list[str] = env.list("AWS_SNS_TOPIC_ARNS", default=[])
# Request size caps (ADR-0027). Django's cap is the largest request Lakio accepts: a
# single send with 10 MB of attachments. Only the send endpoints may use it; everything
# else keeps Django's usual 2.5 MB (core.middleware.RequestSizeLimitMiddleware).
DATA_UPLOAD_MAX_MEMORY_SIZE = 18 * 1024 * 1024
DEFAULT_REQUEST_MAX_BYTES = 2_621_440
LARGE_REQUEST_PATHS: tuple[str, ...] = ("/v1/emails",)

# Private file storage for attachments (ADR-0027): S3 in production, MinIO locally.
# Empty keys use Amazon's normal credential chain (such as the server's IAM role).
S3_ENDPOINT_URL: str = env.str("S3_ENDPOINT_URL", default="")
S3_REGION: str = env.str("S3_REGION", default="eu-west-1")
S3_ACCESS_KEY_ID: str = env.str("S3_ACCESS_KEY_ID", default="")
S3_SECRET_ACCESS_KEY: str = env.str("S3_SECRET_ACCESS_KEY", default="")
S3_BUCKET_NAME: str = env.str("S3_BUCKET_NAME", default="lakio-attachments")
# Create the bucket on first use. Local development only; production buckets are made
# by hand with public access blocked.
S3_CREATE_BUCKET: bool = False
# Names no workspace may add as a sending domain, nor any subdomain of them:
# Lakio's own domain and Amazon's (docs/features/mail/domains.md).
MAIL_RESERVED_DOMAINS: list[str] = env.list(
    "MAIL_RESERVED_DOMAINS",
    default=["lakio.et", "lakio.pro.et", "amazonses.com", "amazonaws.com"],
)
