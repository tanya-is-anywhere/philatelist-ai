"""CSRF protection for cookie-based sessions.

The API authenticates with the ``Authorization: Bearer`` header, which is
immune to CSRF.  If a client chooses to keep credentials in cookies instead,
this double-submit-cookie middleware requires the ``X-CSRF-Token`` header to
match the ``csrf_token`` cookie for every unsafe request.

Requests that carry an ``Authorization`` header are skipped, so the current
frontend keeps working unchanged.
"""

from __future__ import annotations

import secrets

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from app.core.config import settings

SAFE_METHODS = {"GET", "HEAD", "OPTIONS", "TRACE"}


def generate_csrf_token() -> str:
    """Return a cryptographically strong token for the double-submit cookie."""
    return secrets.token_urlsafe(32)


def set_csrf_cookie(response: Response, token: str) -> None:
    """Attach the CSRF cookie to a response.

    The cookie is intentionally readable by JavaScript (``httponly=False``) so
    the SPA can echo it back in the header.
    """
    response.set_cookie(
        key=settings.CSRF_COOKIE_NAME,
        value=token,
        httponly=False,
        samesite="lax",
        secure=settings.CSRF_COOKIE_SECURE,
        path="/",
    )


class CSRFMiddleware(BaseHTTPMiddleware):
    """Reject unsafe cookie-authenticated requests without a matching header."""

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        if self._needs_check(request):
            cookie_token = request.cookies.get(settings.CSRF_COOKIE_NAME, "")
            header_token = request.headers.get(settings.CSRF_HEADER_NAME, "")
            if not cookie_token or not header_token:
                return self._rejection("CSRF token is missing")
            if not secrets.compare_digest(cookie_token, header_token):
                return self._rejection("CSRF token is invalid")

        return await call_next(request)

    @staticmethod
    def _needs_check(request: Request) -> bool:
        if request.method in SAFE_METHODS:
            return False
        # Bearer tokens are not sent automatically by browsers, so CSRF does
        # not apply; only cookie-based auth needs the check.
        if request.headers.get("authorization"):
            return False
        return settings.CSRF_COOKIE_NAME in request.cookies

    @staticmethod
    def _rejection(detail: str) -> JSONResponse:
        # Inline JSON keeps the middleware independent from exception handlers,
        # which are installed on the application, not on middleware.
        return JSONResponse(status_code=403, content={"detail": detail})
