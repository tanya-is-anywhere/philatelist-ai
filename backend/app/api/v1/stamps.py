from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.models import Stamp
from app.db.schemas import StampListResponse, StampSummary
from app.db.session import get_db
from app.services import stamp_service

router = APIRouter(prefix="/stamps", tags=["stamps"])


@router.get("", response_model=StampListResponse)
def read_stamps(
    search: str | None = Query(None, max_length=255, description="Поиск по названию или стране"),
    country: str | None = Query(None, max_length=100, description="Фильтр по стране"),
    year: int | None = Query(None, description="Точный год выпуска"),
    year_from: int | None = Query(None, description="Год выпуска, начиная с"),
    year_to: int | None = Query(None, description="Год выпуска, до"),
    min_price: float | None = Query(None, ge=0, description="Минимальная цена"),
    max_price: float | None = Query(None, ge=0, description="Максимальная цена"),
    sort: str = Query("name", description="name, -name, price, -price, year, -year"),
    limit: int = Query(stamp_service.DEFAULT_PAGE_SIZE, ge=1, le=stamp_service.MAX_PAGE_SIZE),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
) -> StampListResponse:
    """Return a filtered, sorted and paginated page of the stamp catalogue."""
    items, total = stamp_service.list_stamps(
        db,
        search=search,
        country=country,
        year=year,
        year_from=year_from,
        year_to=year_to,
        min_price=min_price,
        max_price=max_price,
        sort=sort,
        limit=limit,
        offset=offset,
    )
    return StampListResponse(
        items=[StampSummary.model_validate(stamp) for stamp in items],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get("/{stamp_id}", response_model=StampSummary)
def read_stamp(
    stamp_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> Stamp:
    """Return one stamp from the catalogue."""
    return stamp_service.get_stamp(db, stamp_id)
