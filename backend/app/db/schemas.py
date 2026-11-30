from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserCreate(BaseModel):
    """Payload for POST /register."""

    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserLogin(BaseModel):
    """Payload for POST /login."""

    email: EmailStr
    password: str
    captcha_token: str | None = None


class UserResponse(BaseModel):
    """Public user representation."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: EmailStr
    is_active: bool


class TokenResponse(BaseModel):
    """Access/refresh token pair returned after login or refresh."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    """Payload for POST /refresh."""

    refresh_token: str


class RecognizedStamp(BaseModel):
    """One stamp found by the AI module."""

    bbox: list[float] = Field(min_length=4, max_length=4)
    bbox_xywh: list[float] | None = None
    confidence: float = Field(default=0.0, ge=0, le=1)
    stamp_id: uuid.UUID | None = None
    name: str | None = None
    price: float | None = None
    country: str | None = None
    year: int | None = None


class RecognizeResponse(BaseModel):
    """Response for POST /recognize."""

    stamps: list[RecognizedStamp]
    message: str | None = None
    image_url: str | None = None


class StampSummary(BaseModel):
    """Compact catalogue stamp data for the frontend."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    price: float | None = None
    country: str | None = None
    year: int | None = None
    url: str | None = None


class CollectionCreate(BaseModel):
    """Payload for POST /collection."""

    stamp_id: uuid.UUID


class CollectionResponse(BaseModel):
    """A stamp saved in the current user's collection."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    stamp_id: uuid.UUID
    added_at: datetime
    stamp: StampSummary
