"""Business logic for the current user's stamp collection.

The API layer stays thin: it parses query/path parameters and delegates all
database access, validation and transaction handling here. ``get_collection``
uses ``selectinload`` so serialising a page never triggers N+1 stamp queries.
"""

from __future__ import annotations

import uuid

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.exceptions import BadRequestError, ConflictError, NotFoundError
from app.db.models import Collection, Stamp, User
from app.db.schemas import CollectionCreate, CollectionListResponse

_SORT_COLUMNS = {
    "added_at": Collection.added_at,
    "-added_at": Collection.added_at.desc(),
    "name": Stamp.name,
    "-name": Stamp.name.desc(),
    "price": Stamp.price,
    "-price": Stamp.price.desc(),
}


def _load_item(db: Session, collection_id: uuid.UUID, user_id: uuid.UUID) -> Collection:
    item = db.scalar(
        select(Collection)
        .options(selectinload(Collection.stamp))
        .where(Collection.id == collection_id, Collection.user_id == user_id)
    )
    if item is None:
        raise NotFoundError("Collection item not found")
    return item


def add_to_collection(
    db: Session,
    current_user: User,
    payload: CollectionCreate,
) -> Collection:
    """Save a catalogue stamp into the current user's collection."""
    if db.get(Stamp, payload.stamp_id) is None:
        raise NotFoundError("Stamp not found")

    existing = db.scalar(
        select(Collection.id).where(
            Collection.user_id == current_user.id,
            Collection.stamp_id == payload.stamp_id,
        )
    )
    if existing is not None:
        raise ConflictError("Stamp is already in your collection")

    item = Collection(user_id=current_user.id, stamp_id=payload.stamp_id)
    db.add(item)
    db.commit()
    db.refresh(item)
    # Populate the stamp relationship without an extra query per item.
    item.stamp = db.get(Stamp, payload.stamp_id)
    return item


def get_collection(
    db: Session,
    current_user: User,
    *,
    limit: int = 100,
    offset: int = 0,
    sort: str = "-added_at",
) -> CollectionListResponse:
    """Return a sorted, paginated page of the user's collection."""
    if sort not in _SORT_COLUMNS:
        raise BadRequestError("Invalid sort parameter")

    conditions = [Collection.user_id == current_user.id]
    needs_stamp_join = sort.lstrip("-") in {"name", "price"}

    base = select(Collection).where(*conditions)
    count_query = select(func.count()).select_from(Collection).where(*conditions)
    if needs_stamp_join:
        base = base.join(Stamp, Collection.stamp_id == Stamp.id)
        count_query = count_query.select_from(Collection).join(
            Stamp, Collection.stamp_id == Stamp.id
        )

    total = db.scalar(count_query) or 0
    items = list(
        db.scalars(
            base.options(selectinload(Collection.stamp))
            .order_by(_SORT_COLUMNS[sort], Collection.id)
            .limit(limit)
            .offset(offset)
        )
    )
    return CollectionListResponse(
        items=items,  # type: ignore[arg-type]  # Pydantic converts ORM objects
        total=total,
        limit=limit,
        offset=offset,
    )


def delete_from_collection(
    db: Session,
    current_user: User,
    collection_id: uuid.UUID,
) -> dict[str, bool]:
    """Remove one stamp from the current user's collection."""
    item = _load_item(db, collection_id, current_user.id)
    db.delete(item)
    db.commit()
    return {"deleted": True}
