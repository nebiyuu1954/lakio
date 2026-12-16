from __future__ import annotations

from .base import *

DEBUG = True

ALLOWED_HOSTS = env.list("DJANGO_ALLOWED_HOSTS", default=["localhost", "127.0.0.1"])

EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# Customer email goes to the local catch-all inbox unless .env says otherwise (IN-8).
MAIL_TRANSPORT = read_mail_transport(default="mailpit")

# MinIO starts empty: make the attachments bucket on first use.
S3_CREATE_BUCKET = True
