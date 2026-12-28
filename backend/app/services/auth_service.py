"""Authentication business logic.

Routers only parse the request and map the result to a response schema; user
lookups, password checks, token issuing/rotation and captcha verification live
here.
"""

from __future__ import annotations

from datetime import datetime, timezone

from jwt import PyJWTError
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import BadRequestError, UnauthorizedError
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    get_password_hash,
    hash_token,
    verify_password,
)
from app.db.models import RefreshSession, User
from app.db.schemas import TokenResponse, UserCreate, UserLogin, UserResponse
from app.services import captcha_service


def _as_utc(value: datetime) -> datetime:
    """Make a datetime timezone-aware (some drivers return naive values)."""
    return value if value.tzinfo is not None else value.replace(tzinfo=timezone.utc)


def _issue_tokens(db: Session, user: User) -> TokenResponse:
    """Create an access/refresh pair and persist the refresh session."""
    access_token = create_access_token(str(user.email))
    refresh_token = create_refresh_token(str(user.email))
    claims = decode_token(refresh_token)

    session = RefreshSession(
        user_id=user.id,
        token_hash=hash_token(refresh_token),
        expires_at=datetime.fromtimestamp(claims["exp"], tz=timezone.utc),
    )
    db.add(session)
    db.commit()

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        user=UserResponse.model_validate(user),
    )


def register_user(db: Session, payload: UserCreate) -> User:
    """Create a new user with a hashed password."""
    email = str(payload.email).lower()

    if db.scalar(select(User.id).where(User.email == email)) is not None:
        raise BadRequestError("User with this email already exists")

    user = User(
        email=email,
        hashed_password=get_password_hash(payload.password),
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        # Two parallel registrations can pass the check above; the unique
        # constraint is the real source of truth.
        db.rollback()
        raise BadRequestError("User with this email already exists")

    db.refresh(user)
    return user


async def authenticate_user(
    db: Session,
    payload: UserLogin,
    *,
    remote_ip: str | None = None,
) -> User:
    """Validate captcha and credentials, returning the active user."""
    if not await captcha_service.verify_captcha(
        payload.captcha_token or "",
        remote_ip=remote_ip,
    ):
        raise BadRequestError("Captcha verification failed")

    user = db.scalar(select(User).where(User.email == str(payload.email).lower()))
    if (
        user is None
        or not user.is_active
        or not verify_password(payload.password, user.hashed_password)
    ):
        raise UnauthorizedError("Invalid email or password")

    return user


def create_token_pair(db: Session, user: User) -> TokenResponse:
    """Issue a fresh token pair for an authenticated user."""
    return _issue_tokens(db, user)


def rotate_refresh_token(db: Session, refresh_token: str) -> TokenResponse:
    """Validate a refresh token, revoke its session and issue a new pair."""
    try:
        claims = decode_token(refresh_token)
    except PyJWTError:
        raise UnauthorizedError("Invalid refresh token")

    if claims.get("type") != "refresh":
        raise UnauthorizedError("Invalid refresh token")

    session = db.scalar(
        select(RefreshSession).where(
            RefreshSession.token_hash == hash_token(refresh_token)
        )
    )
    if (
        session is None
        or session.revoked
        or _as_utc(session.expires_at) <= datetime.now(timezone.utc)
    ):
        raise UnauthorizedError("Refresh session is expired or revoked")

    user = db.get(User, session.user_id)
    if user is None or not user.is_active:
        raise UnauthorizedError("User is not active")

    # Rotate the refresh token: invalidate the old session and issue a new pair.
    session.revoked = True
    db.commit()

    return _issue_tokens(db, user)


def logout_user(db: Session, refresh_token: str) -> dict[str, bool]:
    """Revoke the refresh session associated with the given token."""
    session = db.scalar(
        select(RefreshSession).where(
            RefreshSession.token_hash == hash_token(refresh_token)
        )
    )
    if session is not None and not session.revoked:
        session.revoked = True
        db.commit()
    # Always succeed so clients can complete local logout even if the token
    # is already revoked, expired or unknown.
    return {"logged_out": True}
