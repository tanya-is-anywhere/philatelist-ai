"""hCaptcha verification.

The token is validated against the official ``siteverify`` endpoint.  The
feature is disabled by default so local development and automated tests do not
need real keys; enable it with ``HCAPTCHA_ENABLED=true`` and a real secret.
"""

from __future__ import annotations

import logging

import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)


async def verify_captcha(token: str, remote_ip: str | None = None) -> bool:
    """Return ``True`` when hCaptcha accepts the token.

    Verification is skipped when ``HCAPTCHA_ENABLED`` is false.  When enabled,
    missing tokens and transport/API failures fail closed.
    """
    if not settings.HCAPTCHA_ENABLED:
        return True

    if not token or not token.strip():
        return False

    payload = {
        "secret": settings.HCAPTCHA_SECRET_KEY,
        "response": token.strip(),
    }
    if remote_ip:
        payload["remoteip"] = remote_ip

    try:
        async with httpx.AsyncClient(timeout=settings.HCAPTCHA_TIMEOUT_SECONDS) as client:
            response = await client.post(settings.HCAPTCHA_VERIFY_URL, data=payload)
            response.raise_for_status()
            data = response.json()
    except (httpx.HTTPError, ValueError):
        logger.warning("hCaptcha verification request failed", exc_info=True)
        return False

    if not data.get("success"):
        logger.info("hCaptcha rejected token: %s", data.get("error-codes"))
        return False

    return True
