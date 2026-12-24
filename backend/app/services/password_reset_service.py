"""Single-use password reset tokens and optional SMTP delivery.

Tokens are random secrets: only their SHA-256 hash is stored in the database,
so a database leak cannot be used to reset accounts. When SMTP is not configured
the token/URL is returned in the response for local development and QA; set
SMTP_HOST and PASSWORD_RESET_RETURN_TOKEN=false in production.
"""

from __future__ import annotations

import logging
import secrets
import smtplib
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import BadRequestError
from app.core.security import get_password_hash, hash_token
from app.db.models import PasswordResetToken, RefreshSession, User
from app.db.schemas import (
    PasswordResetConfirm,
    PasswordResetRequest,
    PasswordResetResponse,
)

logger = logging.getLogger(__name__)

GENERIC_RESPONSE = "Если аккаунт с таким email существует, инструкции отправлены."


def _send_reset_email(email: str, reset_url: str) -> None:
    message = EmailMessage()
    message["Subject"] = settings.PASSWORD_RESET_SUBJECT
    message["From"] = settings.SMTP_FROM
    message["To"] = email
    message.set_content(
        "Для восстановления пароля перейдите по ссылке:\n"
        f"{reset_url}\n\n"
        "Ссылка действует ограниченное время и может быть использована один раз. "
        "Если вы не запрашивали сброс, проигнорируйте это письмо.\n"
    )

    with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=10) as smtp:
        if settings.SMTP_USE_TLS:
            smtp.starttls()
        if settings.SMTP_USER:
            smtp.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
        smtp.send_message(message)


def request_password_reset(
    db: Session, payload: PasswordResetRequest
) -> PasswordResetResponse:
    """Create a reset token and send it by email (or return locally)."""
    email = str(payload.email).lower()
    user = db.scalar(select(User).where(User.email == email))

    if user is None or not user.is_active:
        # Do not reveal whether an account exists.
        return PasswordResetResponse(message=GENERIC_RESPONSE)

    token = secrets.token_urlsafe(32)
    expires_at = datetime.now(timezone.utc) + timedelta(
        minutes=settings.PASSWORD_RESET_TOKEN_EXPIRE_MINUTES
    )
    db.add(
        PasswordResetToken(
            user_id=user.id,
            token_hash=hash_token(token),
            expires_at=expires_at,
        )
    )
    db.commit()

    reset_url = f"{settings.FRONTEND_URL.rstrip('/')}/reset-password?token={token}"

    if settings.SMTP_HOST:
        try:
            _send_reset_email(email, reset_url)
        except Exception:
            logger.exception("Failed to send password reset email to %s", email)
            raise BadRequestError("Could not send password reset email")

    if settings.PASSWORD_RESET_RETURN_TOKEN and not settings.SMTP_HOST:
        return PasswordResetResponse(
            message=GENERIC_RESPONSE,
            reset_token=token,
            reset_url=reset_url,
        )
    return PasswordResetResponse(message=GENERIC_RESPONSE)


def confirm_password_reset(db: Session, payload: PasswordResetConfirm) -> dict[str, str]:
    """Validate a single-use token, update the password and revoke all sessions."""
    now = datetime.now(timezone.utc)
    token_hash = hash_token(payload.token)
    reset_token = db.scalar(
        select(PasswordResetToken).where(
            PasswordResetToken.token_hash == token_hash,
            PasswordResetToken.used.is_(False),
        )
    )
    expires_at = (
        reset_token.expires_at if reset_token is not None else None
    )
    if expires_at is not None and expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)

    if (
        reset_token is None
        or expires_at is None
        or expires_at <= now
    ):
        raise BadRequestError("Invalid or expired reset token")

    user = db.get(User, reset_token.user_id)
    if user is None or not user.is_active:
        raise BadRequestError("Invalid or expired reset token")

    user.hashed_password = get_password_hash(payload.new_password)
    reset_token.used = True
    # Invalidate all active refresh sessions; access JWTs expire on their own.
    for session in db.scalars(
        select(RefreshSession).where(
            RefreshSession.user_id == user.id,
            RefreshSession.revoked.is_(False),
        )
    ):
        session.revoked = True
    db.commit()

    return {"message": "Пароль успешно обновлён"}
