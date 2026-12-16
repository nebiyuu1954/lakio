from __future__ import annotations

from .base import *

DEBUG = False

PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.MD5PasswordHasher",
]

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
    },
}

CELERY_TASK_ALWAYS_EAGER = False

EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"

# Tests talk to a fake SES (moto), never to Mailpit or real AWS (IN-8).
MAIL_TRANSPORT = "ses"

# The fake Amazon cannot report a send rate; keep the limiter out of the way of other tests.
AWS_SES_SEND_RATE_FALLBACK = 1000.0

# Tests talk to a fake S3 (moto), never to MinIO.
S3_ENDPOINT_URL = ""
S3_ACCESS_KEY_ID = ""
S3_SECRET_ACCESS_KEY = ""
S3_BUCKET_NAME = "lakio-test-attachments"
S3_CREATE_BUCKET = True
