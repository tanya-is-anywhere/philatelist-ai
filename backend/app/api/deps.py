from __future__ import annotations

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import PyJWTError
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import decode_token
from app.db.models import User
from app.db.session import get_db

# HTTPBearer works with the JSON /login contract in Swagger's Authorize dialog:
# OAuth2PasswordBearer expected form-urlencoded credentials and broke Authorize.
bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    """Return the user behind a valid access token."""
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials is None or credentials.scheme.lower() != "bearer":
        raise credentials_error

    try:
        claims = decode_token(credentials.credentials)
    except PyJWTError:
        raise credentials_error

    if claims.get("type") != "access" or not claims.get("sub"):
        raise credentials_error

    user = db.scalar(select(User).where(User.email == str(claims["sub"]).lower()))
    if user is None or not user.is_active:
        raise credentials_error

    return user
