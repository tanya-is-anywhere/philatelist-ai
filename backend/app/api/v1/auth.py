from __future__ import annotations

from fastapi import APIRouter, Depends, Request, Response, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.csrf import generate_csrf_token, set_csrf_cookie
from app.db.models import User
from app.db.schemas import (
    CsrfTokenResponse,
    RefreshRequest,
    TokenResponse,
    UserCreate,
    UserLogin,
    UserResponse,
)
from app.db.session import get_db
from app.services import auth_service

router = APIRouter(tags=["auth"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(payload: UserCreate, db: Session = Depends(get_db)) -> User:
    """Create a user account."""
    return auth_service.register_user(db, payload)


@router.post("/login", response_model=TokenResponse)
async def login(
    payload: UserLogin,
    request: Request,
    db: Session = Depends(get_db),
) -> TokenResponse:
    """Verify captcha and credentials, then return an access/refresh pair."""
    remote_ip = request.client.host if request.client else None
    user = await auth_service.authenticate_user(db, payload, remote_ip=remote_ip)
    return auth_service.create_token_pair(db, user)


@router.post("/refresh", response_model=TokenResponse)
def refresh(payload: RefreshRequest, db: Session = Depends(get_db)) -> TokenResponse:
    """Rotate a refresh token and return a new pair."""
    return auth_service.rotate_refresh_token(db, payload.refresh_token)


@router.get("/csrf", response_model=CsrfTokenResponse)
def issue_csrf_token(response: Response) -> CsrfTokenResponse:
    """Issue a CSRF cookie/token pair for cookie-based clients."""
    token = generate_csrf_token()
    set_csrf_cookie(response, token)
    return CsrfTokenResponse(
        csrf_token=token,
        header_name=settings.CSRF_HEADER_NAME,
    )
