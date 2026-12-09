"""Domain name rules (docs/features/mail/domains.md, "Name rules")."""

from __future__ import annotations

import re

from django.conf import settings

from apps.mail.models.domain import MAX_DOMAIN_NAME_LENGTH

_LABEL = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$")


class InvalidDomainName(ValueError):
    """The name cannot be a sending domain; the message says why, in plain words."""


def normalize_domain_name(raw: str) -> str:
    """Return the stored form of `raw`, or raise `InvalidDomainName`.

    Lowercase, no trailing dot, international names in their ASCII (`xn--`) form.
    """
    name = raw.strip().lower().rstrip(".")
    if not name:
        raise InvalidDomainName("Enter a domain name, such as mail.example.com.")
    try:
        name = name.encode("idna").decode("ascii")
    except UnicodeError as exc:
        raise InvalidDomainName("This is not a valid domain name.") from exc
    if len(name) > MAX_DOMAIN_NAME_LENGTH:
        raise InvalidDomainName("A domain name can be at most 253 characters.")

    labels = name.split(".")
    if len(labels) < 2:
        raise InvalidDomainName("Enter a full domain name, such as mail.example.com.")
    if not all(_LABEL.match(label) for label in labels):
        raise InvalidDomainName("This is not a valid domain name.")
    if labels[-1].isdigit():
        raise InvalidDomainName("Enter a domain name, not an IP address.")

    for reserved in settings.MAIL_RESERVED_DOMAINS:
        if name == reserved or name.endswith(f".{reserved}"):
            raise InvalidDomainName("This domain cannot be used as a sending domain.")
    return name
