from __future__ import annotations

from django.core.exceptions import ImproperlyConfigured

from .base import *

DEBUG = False
ENABLE_API_DOCS = env.bool("ENABLE_API_DOCS", default=False)

SECRET_KEY = env.str("DJANGO_SECRET_KEY")

CURRENT_PEPPER_VERSION = env.int("CURRENT_PEPPER_VERSION")
SERVER_PEPPERS = {
    CURRENT_PEPPER_VERSION: env.str(f"SERVER_PEPPER_V{CURRENT_PEPPER_VERSION}").encode("utf-8"),
}
for _pepper_version in range(1, 10):
    _pepper_val = env.str(f"SERVER_PEPPER_V{_pepper_version}", default="")
    if _pepper_val and _pepper_version not in SERVER_PEPPERS:
        SERVER_PEPPERS[_pepper_version] = _pepper_val.encode("utf-8")

DATABASES = {
    "default": env.db("DATABASE_URL"),
}

SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

# Production always sends through Amazon SES; the local inbox stand-in is refused (IN-8).
if MAIL_TRANSPORT != "ses":
    raise ImproperlyConfigured("MAIL_TRANSPORT must be 'ses' in production.")
