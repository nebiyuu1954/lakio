from __future__ import annotations

from .base import *

DEBUG = False

SECRET_KEY = env.str("DJANGO_SECRET_KEY")

DATABASES = {
    "default": env.db("DATABASE_URL"),
}

SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
