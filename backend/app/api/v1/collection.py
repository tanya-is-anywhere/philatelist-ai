from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.models import Collection, Stamp, User
from app.db.schemas import CollectionCreate, CollectionResponse
from app.db.session import get_db

router = APIRouter(prefix="/collection", tags=["collection"])


@router.post("", response_model=CollectionResponse, status_code=status.HTTP_201_CREATED)
def add_to_collection(
    payload: CollectionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Collection:
    """Save a catalogue stamp into the current user's collection."""
    stamp = db.get(Stamp, payload.stamp_id)
    if stamp is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Stamp not found",
        )

    existing = db.scalar(
        select(Collection).where(
            Collection.user_id == current_user.id,
            Collection.stamp_id == payload.stamp_id,
        )
    )
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Stamp is already in your collection",
        )

    item = Collection(user_id=current_user.id, stamp_id=payload.stamp_id)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.get("", response_model=list[CollectionResponse])
def get_collection(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[Collection]:
    """Return all stamps saved by the current user."""
    return list(
        db.scalars(
            select(Collection)
            .where(Collection.user_id == current_user.id)
            .order_by(Collection.added_at.desc())
        )
    )


@router.delete("/{collection_id}")
def delete_from_collection(
    collection_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict[str, bool]:
    """Remove one stamp from the current user's collection."""
    item = db.scalar(
        select(Collection).where(
            Collection.id == collection_id,
            Collection.user_id == current_user.id,
        )
    )
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Collection item not found",
        )

    db.delete(item)
    db.commit()
    return {"deleted": True}
