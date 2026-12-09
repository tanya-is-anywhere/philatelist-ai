from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Stamp
from app.db.session import get_db

router = APIRouter(prefix="/stamps", tags=["stamps"])


@router.get("/", response_model=list[dict])
def list_stamps(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)) -> list[dict]:
    """Return a list of stamps with optional pagination."""
    stmt = select(Stamp).offset(skip).limit(limit)
    result = db.execute(stmt).scalars().all()
    return [
        {
            "id": str(stamp.id),
            "name": stamp.name,
            "price": stamp.price,
            "country": stamp.country,
            "year": stamp.year,
        }
        for stamp in result
    ]


@router.get("/{stamp_id}", response_model=dict)
def get_stamp(stamp_id: str, db: Session = Depends(get_db)) -> dict:
    """Return a single stamp by ID."""
    try:
        stamp_uuid = uuid.UUID(stamp_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Stamp not found",
        )
    stmt = select(Stamp).where(Stamp.id == stamp_uuid)
    stamp = db.execute(stmt).scalar_one_or_none()
    if stamp is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Stamp not found",
        )
    return {
        "id": str(stamp.id),
        "name": stamp.name,
        "price": stamp.price,
        "country": stamp.country,
        "year": stamp.year,
        "url": stamp.url,
    }