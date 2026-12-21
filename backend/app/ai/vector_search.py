"""Nearest catalogue matches using pgvector cosine distance (<=>, not L2 <->)."""

from __future__ import annotations

import math
from typing import Sequence

from app.ai.embedder import EMBEDDING_DIM, get_embedding
from app.db.models import Stamp
from sqlalchemy import select
from sqlalchemy.orm import Session


def validate_embedding(embedding: Sequence[float]) -> list[float]:
    vector = [float(v) for v in embedding]
    if len(vector) != EMBEDDING_DIM or not all(math.isfinite(v) for v in vector):
        raise ValueError(f"Expected {EMBEDDING_DIM} finite numbers")
    norm = math.sqrt(sum(v * v for v in vector))
    if not math.isfinite(norm) or norm == 0:
        raise ValueError("Zero embeddings cannot be compared")
    return [v / norm for v in vector]


def search_by_embedding(
    db: Session,
    embedding: Sequence[float],
    *,
    top_k: int = 5,
    min_similarity: float = 0.8,
) -> list[dict]:
    """Return metadata ordered by similarity. No session ownership or commits."""
    if not 1 <= top_k <= 100 or not -1 <= min_similarity <= 1:
        raise ValueError("Invalid top_k or min_similarity")
    vector = validate_embedding(embedding)
    if db.get_bind().dialect.name != "postgresql":
        raise ValueError("Vector search requires PostgreSQL with pgvector")
    distance = Stamp.embedding.cosine_distance(vector).label("distance")
    query = (
        select(Stamp.id, Stamp.name, Stamp.price, Stamp.country, Stamp.year, distance)
        .where(Stamp.embedding.is_not(None))
        .where(distance <= 1 - min_similarity)
        .order_by(distance, Stamp.id)
        .limit(top_k)
    )
    return [
        {
            "stamp_id": row.id,
            "name": row.name,
            "price": float(row.price) if row.price is not None else None,
            "country": row.country,
            "year": row.year,
            "similarity": max(-1.0, min(1.0, 1 - float(row.distance))),
        }
        for row in db.execute(query)
    ]


def search_similar_stamp(
    image_path: str, db: Session, *, top_k: int = 5, min_similarity: float = 0.8
) -> list[dict]:
    return search_by_embedding(
        db, get_embedding(image_path), top_k=top_k, min_similarity=min_similarity
    )
