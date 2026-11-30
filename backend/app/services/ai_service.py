"""Application service that bridges uploads with the AI detector."""

from __future__ import annotations

import asyncio
import uuid

from app.ai.detector import detect_stamps
from app.db.schemas import RecognizedStamp


def _xyxy_to_xywh(bbox: list[float]) -> list[float]:
    x1, y1, x2, y2 = bbox
    return [x1, y1, x2 - x1, y2 - y1]


def _parse_uuid(value: object) -> uuid.UUID | None:
    if isinstance(value, uuid.UUID):
        return value
    if isinstance(value, str):
        try:
            return uuid.UUID(value)
        except ValueError:
            return None
    return None


async def process_image(image_path: str) -> list[RecognizedStamp]:
    """Run detection off the event loop and normalise its output."""
    raw_detections = await asyncio.to_thread(detect_stamps, image_path)

    stamps: list[RecognizedStamp] = []
    for item in raw_detections:
        bbox = item.get("bbox") or item.get("box")
        if not bbox or len(bbox) != 4:
            continue

        try:
            coords = [float(value) for value in bbox]
        except (TypeError, ValueError):
            continue

        try:
            confidence = max(0.0, min(1.0, float(item.get("confidence", 0.0))))
        except (TypeError, ValueError):
            confidence = 0.0

        stamps.append(
            RecognizedStamp(
                bbox=coords,
                bbox_xywh=_xyxy_to_xywh(coords),
                confidence=confidence,
                stamp_id=_parse_uuid(item.get("stamp_id")),
                name=item.get("name"),
                price=item.get("price"),
                country=item.get("country"),
                year=item.get("year"),
            )
        )

    return stamps
