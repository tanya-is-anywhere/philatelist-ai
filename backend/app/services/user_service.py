"""User profile helpers.

The API layer only needs to resolve the authenticated user, so this module
keeps a single source of truth for user lookups and profile reads.
"""

from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.db.models import User


def get_user_by_id(db: Session, user_id: uuid.UUID) -> User | None:
    """Return a user by primary key or ``None``."""
    return db.get(User, user_id)


def get_user_by_email(db: Session, email: str) -> User | None:
    """Return a user by e-mail (case-insensitive)."""
    return db.scalar(select(User).where(User.email == email.strip().lower()))


def get_user_profile(db: Session, user_id: uuid.UUID) -> User:
    """Return the profile of an existing user.

    Raises:
        NotFoundError: when the user no longer exists (e.g. deleted account).
    """
    user = get_user_by_id(db, user_id)
    if user is None:
        raise NotFoundError("User not found")
    return user
