"""`POST /webhooks/ses/`: where Amazon SNS delivers SES reports (ADR-0022).

Neither auth plane applies: Amazon proves itself with a signature on every message.
SNS sends `text/plain` JSON, so this is a plain Django view, not a DRF one.
"""

from __future__ import annotations

import json
import logging
import uuid

from django.http import HttpRequest, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from apps.mail.features.sns_feedback import services, verification
from apps.mail.features.sns_feedback.verification import RejectedReport
from core.middleware import get_current_request_id

logger = logging.getLogger(__name__)

# SNS messages are at most 256 KB; the envelope adds a little.
MAX_REQUEST_BYTES = 300 * 1024


def _answer(code: str, status: int, request: HttpRequest) -> JsonResponse:
    request_id = getattr(request, "request_id", None)
    if not isinstance(request_id, str) or not request_id:
        request_id = get_current_request_id() or str(uuid.uuid4())
    message = "Accepted." if status < 300 else "The report was refused."
    return JsonResponse(
        {"code": code, "message": message, "details": {}, "request_id": request_id},
        status=status,
    )


@csrf_exempt
@require_POST
def ses_report(request: HttpRequest) -> JsonResponse:
    """Check an SNS message and save it; a background job applies it."""
    try:
        size = int(request.META.get("CONTENT_LENGTH") or 0)
    except ValueError:
        size = 0
    if size > MAX_REQUEST_BYTES:
        return _answer("REQUEST_TOO_LARGE", 413, request)

    try:
        envelope = json.loads(request.body)
        verified = verification.verify(envelope)
        if verified.type == verification.SUBSCRIPTION_CONFIRMATION:
            # Signed by Amazon and for our own topic: confirm by visiting Amazon's link.
            verification.fetch_from_amazon(verified.subscribe_url)
            logger.info("SNS subscription confirmed [topic=%s]", verified.topic_arn)
            return _answer("SUBSCRIPTION_CONFIRMED", 200, request)
        if verified.type == verification.UNSUBSCRIBE_CONFIRMATION:
            logger.warning("SNS unsubscribed [topic=%s]", verified.topic_arn)
            return _answer("OK", 200, request)
        created = services.receive(verified)
    except ValueError:
        return _answer("MALFORMED", 400, request)
    except RejectedReport as rejected:
        logger.warning("SNS report refused [code=%s]", rejected.code)
        return _answer(rejected.code, rejected.status, request)
    return _answer("RECEIVED" if created else "DUPLICATE", 200, request)
