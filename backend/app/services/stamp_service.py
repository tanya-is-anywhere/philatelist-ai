"""Catalogue queries for stamps.

Filtering lives here so the router stays a thin controller and the same logic
can be reused by collection/recognition features.
"""

from __future__ import annotations

import uuid

from sqlalchemy import Select, func, or_, select
from sqlalchemy.orm import Session

from app.core.exceptions import BadRequestError, NotFoundError
from app.db.models import Stamp

MAX_PAGE_SIZE = 100
DEFAULT_PAGE_SIZE = 20
MIN_YEAR = 1800
MAX_YEAR = 2100

_SORT_COLUMNS = {
    "name": Stamp.name,
    "price": Stamp.price,
    "year": Stamp.year,
    "created_at": Stamp.created_at,
}


def _build_filters(
    *,
    search: str | None,
    country: str | None,
    year: int | None,
    year_from: int | None,
    year_to: int | None,
    min_price: float | None,
    max_price: float | None,
) -> list:
    conditions = []

    if search and search.strip():
        pattern = f"%{search.strip()}%"
        conditions.append(or_(Stamp.name.ilike(pattern), Stamp.country.ilike(pattern)))

    if country and country.strip():
        conditions.append(Stamp.country.ilike(f"%{country.strip()}%"))

    if year is not None:
        conditions.append(Stamp.year == year)
    else:
        if year_from is not None:
            conditions.append(Stamp.year >= year_from)
        if year_to is not None:
            conditions.append(Stamp.year <= year_to)

    if min_price is not None:
        conditions.append(Stamp.price >= min_price)
    if max_price is not None:
        conditions.append(Stamp.price <= max_price)

    return conditions


def _apply_sort(stmt: Select, sort: str) -> Select:
    key = (sort or "name").strip()
    descending = key.startswith("-")
    column = _SORT_COLUMNS.get(key.lstrip("-"))
    if column is None:
        raise BadRequestError(
            f"Unsupported sort value: {sort}. "
            "Use name, -name, price, -price, year, -year, created_at or -created_at."
        )
    ordered = column.desc() if descending else column.asc()
    # Stable ordering keeps pagination deterministic for equal values.
    return stmt.order_by(ordered, Stamp.id.asc())


def list_stamps(
    db: Session,
    *,
    search: str | None = None,
    country: str | None = None,
    year: int | None = None,
    year_from: int | None = None,
    year_to: int | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    sort: str = "name",
    limit: int = DEFAULT_PAGE_SIZE,
    offset: int = 0,
) -> tuple[list[Stamp], int]:
    """Return one page of stamps and the total number of matches."""
    if limit < 1 or limit > MAX_PAGE_SIZE:
        raise BadRequestError(f"limit must be between 1 and {MAX_PAGE_SIZE}")
    if offset < 0:
        raise BadRequestError("offset must be non-negative")
    if year_from is not None and year_to is not None and year_from > year_to:
        raise BadRequestError("year_from must be less than or equal to year_to")
    if min_price is not None and max_price is not None and min_price > max_price:
        raise BadRequestError("min_price must be less than or equal to max_price")
    if year is not None and not (MIN_YEAR <= year <= MAX_YEAR):
        raise BadRequestError(f"year must be between {MIN_YEAR} and {MAX_YEAR}")

    conditions = _build_filters(
        search=search,
        country=country,
        year=year,
        year_from=year_from,
        year_to=year_to,
        min_price=min_price,
        max_price=max_price,
    )

    total = db.scalar(
        select(func.count()).select_from(Stamp).where(*conditions)
    ) or 0

    stmt = _apply_sort(select(Stamp).where(*conditions), sort)
    items = list(db.scalars(stmt.limit(limit).offset(offset)))
    return items, total


def get_stamp(db: Session, stamp_id: uuid.UUID) -> Stamp:
    """Return a single stamp or raise a 404."""
    stamp = db.get(Stamp, stamp_id)
    if stamp is None:
        raise NotFoundError("Stamp not found")
    return stamp
