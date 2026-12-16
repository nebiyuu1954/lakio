from __future__ import annotations

from apps.mail.models.attachment import Attachment
from apps.mail.models.domain import Domain
from apps.mail.models.idempotency_key import IdempotencyKey
from apps.mail.models.message import Message
from apps.mail.models.message_event import MessageEvent
from apps.mail.models.ses_report import SesReport
from apps.mail.models.suppression import Suppression

__all__ = [
    "Attachment",
    "Domain",
    "IdempotencyKey",
    "Message",
    "MessageEvent",
    "SesReport",
    "Suppression",
]
