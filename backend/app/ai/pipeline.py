"""Enrich existing detections without changing the bbox/confidence API contract."""

from __future__ import annotations

import logging
import math

from app.ai.embedder import get_embedding
from app.ai.vector_search import search_by_embedding
from PIL import Image, ImageOps
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


def enrich_detections(
    image_path: str, detections: list[dict], db: Session, *, min_similarity: float = 0.8
) -> list[dict]:
    if not detections:
        return []
    output = []
    with Image.open(image_path) as source:
        image = ImageOps.exif_transpose(source).convert("RGB")
    for detection in detections:
        item = dict(detection)
        x1, y1, x2, y2 = item["bbox"]
        left, top = max(0, math.floor(x1)), max(0, math.floor(y1))
        right, bottom = (
            min(image.width, math.ceil(x2)),
            min(image.height, math.ceil(y2)),
        )
        if left < right and top < bottom:
            vector = get_embedding(image.crop((left, top, right, bottom)))
            matches = search_by_embedding(
                db, vector, top_k=1, min_similarity=min_similarity
            )
            if matches:
                item.update({k: v for k, v in matches[0].items() if k != "similarity"})
        output.append(item)
    return output
