"""One sending speed limit shared by every worker (WK-2, ADR-0026).

Amazon counts its maximum send rate in recipients per second for the whole account.
Every worker asks this limiter before handing an email to Amazon. The count lives in
the shared cache (Redis in every real environment), one counter per clock second, so
all workers draw from the same allowance. Plunk's queue uses the same "at most N per
second" window (`plunk/apps/api/src/jobs/email-processor.ts:435-438`).
"""

from __future__ import annotations

import logging
import math
import time
from collections.abc import Callable

from django.conf import settings
from django.core.cache import cache

logger = logging.getLogger(__name__)

RATE_CACHE_KEY = "mail:ses:max-send-rate"
WINDOW_KEY = "mail:ses:sent:{second}"
RATE_TTL_SECONDS = 600  # ask Amazon again every 10 minutes
FALLBACK_TTL_SECONDS = 60  # after a failed lookup, try Amazon again sooner
WINDOW_TTL_SECONDS = 5
MAX_WAIT_SECONDS = 10.0


def max_send_rate() -> int:
    """Recipients per second this account may send, from Amazon, cached for 10 minutes.

    If Amazon cannot be asked, the `AWS_SES_SEND_RATE_FALLBACK` setting is used
    (default 1, Amazon's starting limit). Mailpit has no limit worth keeping.
    """
    cached = cache.get(RATE_CACHE_KEY)
    if cached is not None:
        return int(cached)
    rate: float
    ttl = RATE_TTL_SECONDS
    try:
        from apps.mail.features.sending.delivery import ses_client

        rate = float(ses_client().get_account()["SendQuota"]["MaxSendRate"])
    except Exception as exc:  # any failure: fall back, never block sending on this
        logger.warning(
            "Could not read the SES send rate (%s); using the fallback", type(exc).__name__
        )
        rate = float(settings.AWS_SES_SEND_RATE_FALLBACK)
        ttl = FALLBACK_TTL_SECONDS
    per_second = max(1, math.floor(rate))
    cache.set(RATE_CACHE_KEY, per_second, ttl)
    return per_second


def _take(units: int, rate: int, second: int) -> bool:
    key = WINDOW_KEY.format(second=second)
    cache.add(key, 0, WINDOW_TTL_SECONDS)
    try:
        used = cache.incr(key, units)
    except ValueError:  # the counter expired between the two calls
        cache.set(key, units, WINDOW_TTL_SECONDS)
        used = units
    if used <= rate:
        return True
    if used == units:
        # One email with more recipients than a whole second allows goes alone in an
        # empty second, or it could never be sent.
        return True
    cache.decr(key, units)  # give back what did not fit
    return False


def acquire(
    units: int,
    *,
    clock: Callable[[], float] = time.time,
    sleep: Callable[[float], None] = time.sleep,
    max_wait: float = MAX_WAIT_SECONDS,
) -> bool:
    """Wait until `units` recipients fit into the shared allowance; False after `max_wait`."""
    if settings.MAIL_TRANSPORT == "mailpit":
        return True
    rate = max_send_rate()
    deadline = clock() + max_wait
    while True:
        now = clock()
        if _take(units, rate, int(now)):
            return True
        if now >= deadline:
            return False
        sleep(min(1.0 - (now % 1.0) + 0.01, max(0.0, deadline - now)))
