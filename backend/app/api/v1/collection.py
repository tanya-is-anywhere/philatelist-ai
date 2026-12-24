from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.models import Collection, User
from app.db.schemas import (
    CollectionCreate,
    CollectionListResponse,
    CollectionResponse,
)
from app.db.session import get_db
from app.services import collection_service

router = APIRouter(prefix="/collection", tags=["collection"])


@router.post("", response_model=CollectionResponse, status_code=status.HTTP_201_CREATED)
def add_to_collection(
    payload: CollectionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Collection:
    """Save a catalogue stamp into the current user's collection."""
    return collection_service.add_to_collection(db, current_user, payload)


@router.get("", response_model=CollectionListResponse)
def get_collection(
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
    sort: str = Query("-added_at"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> CollectionListResponse:
    """Return a sorted, paginated page of stamps saved by the current user."""
    return collection_service.get_collection(
        db, current_user, limit=limit, offset=offset, sort=sort
    )


@router.delete("/{collection_id}")
def delete_from_collection(
    collection_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict[str, bool]:
    """Remove one stamp from the current user's collection."""
    return collection_service.delete_from_collection(db, current_user, collection_id)
