from __future__ import annotations

import uuid
from datetime import datetime, timezone

from app.db.base import Base
from pgvector.sqlalchemy import Vector
from sqlalchemy import (
    JSON,
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    UniqueConstraint,
    Uuid,
    func,
)
from sqlalchemy.orm import deferred, relationship


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    """Application user."""

    __tablename__ = "users"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), nullable=False, unique=True, index=True)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, nullable=False, default=True, server_default="true")
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)

    refresh_sessions = relationship(
        "RefreshSession",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    collections = relationship(
        "Collection",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    password_reset_tokens = relationship(
        "PasswordResetToken",
        back_populates="user",
        cascade="all, delete-orphan",
    )


class PasswordResetToken(Base):
    """A single-use, expiring password reset token (stored hashed)."""

    __tablename__ = "password_reset_tokens"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    token_hash = Column(String(64), nullable=False, unique=True, index=True)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    used = Column(Boolean, nullable=False, default=False, server_default="false")
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)

    user = relationship("User", back_populates="password_reset_tokens")


class RefreshSession(Base):
    """A stored (hashed) refresh token issued to a user."""

    __tablename__ = "refresh_sessions"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    token_hash = Column(String(64), nullable=False, unique=True, index=True)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
    revoked = Column(Boolean, nullable=False, default=False, server_default="false")

    user = relationship("User", back_populates="refresh_sessions")


class Stamp(Base):
    """Postage stamp reference data."""

    __tablename__ = "stamps"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False, index=True)
    country = Column(String(100), nullable=True)
    year = Column(Integer, nullable=True)
    price = Column(Numeric(12, 2), nullable=True, index=True)
    url = Column(String(1024), nullable=True)  # Ссылка на картинку
    # Deferred: catalogue/auth queries remain usable before the optional AI migration.
    embedding = deferred(
        Column(Vector(384).with_variant(JSON(), "sqlite"), nullable=True)
    )
    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=_utcnow,
        server_default=func.now(),
    )

    collections = relationship("Collection", back_populates="stamp")


class Collection(Base):
    """A stamp saved by a user into their personal collection."""

    __tablename__ = "collections"
    __table_args__ = (
        UniqueConstraint("user_id", "stamp_id", name="uq_collections_user_stamp"),
    )

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    stamp_id = Column(
        Uuid(as_uuid=True),
        ForeignKey("stamps.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    added_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=_utcnow,
        server_default=func.now(),
    )

    user = relationship("User", back_populates="collections")
    stamp = relationship("Stamp", back_populates="collections")
