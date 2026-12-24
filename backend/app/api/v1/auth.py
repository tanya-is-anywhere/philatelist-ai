from __future__ import annotations

from fastapi import APIRouter, Depends, Request, Response, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.csrf import generate_csrf_token, set_csrf_cookie
from app.core.rate_limit import (
    rate_limit_login,
    rate_limit_password_reset,
    rate_limit_register,
)
from app.db.models import User
from app.db.schemas import (
    CsrfTokenResponse,
    LogoutRequest,
    PasswordResetConfirm,
    PasswordResetRequest,
    PasswordResetResponse,
    RefreshRequest,
    TokenResponse,
    UserCreate,
    UserLogin,
    UserResponse,
)
from app.db.session import get_db
from app.services import auth_service, password_reset_service

router = APIRouter(tags=["auth"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[rate_limit_register],
)
def register(payload: UserCreate, db: Session = Depends(get_db)) -> User:
    """Create a user account."""
    return auth_service.register_user(db, payload)


@router.post("/login", response_model=TokenResponse, dependencies=[rate_limit_login])
async def login(
    payload: UserLogin,
    request: Request,
    db: Session = Depends(get_db),
) -> TokenResponse:
    """Verify captcha and credentials, then return an access/refresh pair and the user."""
    remote_ip = request.client.host if request.client else None
    user = await auth_service.authenticate_user(db, payload, remote_ip=remote_ip)
    return auth_service.create_token_pair(db, user)


@router.post("/refresh", response_model=TokenResponse)
def refresh(payload: RefreshRequest, db: Session = Depends(get_db)) -> TokenResponse:
    """Rotate a refresh token and return a new pair."""
    return auth_service.rotate_refresh_token(db, payload.refresh_token)


@router.post("/logout")
def logout(
    payload: LogoutRequest,
    response: Response,
    db: Session = Depends(get_db),
) -> dict[str, bool]:
    """Revoke the refresh session and clear the CSRF cookie."""
    result = auth_service.logout_user(db, payload.refresh_token)
    response.delete_cookie(settings.CSRF_COOKIE_NAME, path="/")
    return result


@router.post(
    "/password-reset",
    response_model=PasswordResetResponse,
    dependencies=[rate_limit_password_reset],
)
def request_password_reset(
    payload: PasswordResetRequest,
    db: Session = Depends(get_db),
) -> PasswordResetResponse:
    """Issue a single-use password reset token."""
    return password_reset_service.request_password_reset(db, payload)


@router.post(
    "/password-reset/confirm",
    dependencies=[rate_limit_password_reset],
)
def confirm_password_reset(
    payload: PasswordResetConfirm,
    db: Session = Depends(get_db),
) -> dict[str, str]:
    """Apply a new password using a valid reset token."""
    return password_reset_service.confirm_password_reset(db, payload)


@router.get("/csrf", response_model=CsrfTokenResponse)
def issue_csrf_token(response: Response) -> CsrfTokenResponse:
    """Issue a CSRF cookie/token pair for cookie-based clients."""
    token = generate_csrf_token()
    set_csrf_cookie(response, token)
    return CsrfTokenResponse(
        csrf_token=token,
        header_name=settings.CSRF_HEADER_NAME,
    )
