"""Application service that bridges uploads with the AI detector.

The detector from the AI team may return plain YOLO boxes or an extended JSON
payload with catalogue metadata (``name``, ``price``, ``country``, ``year``,
``stamp_id``).  This module normalises both shapes into
:class:`~app.db.schemas.RecognizedStamp` objects, so the API never exposes raw
detector output.
"""

from __future__ import annotations

import asyncio
import logging
import math
import re
import uuid
from typing import Any

from app.ai.detector import detect_stamps
from app.core.config import settings
from app.db.schemas import RecognizedStamp

_PAYLOAD_KEYS = ("stamps", "detections", "results", "items")
_BBOX_KEYS = ("bbox", "box", "xyxy")
_YEAR_RE = re.compile(r"(1[6-9]\d{2}|20\d{2}|21\d{2})")
_PRICE_RE = re.compile(r"-?\d+(?:\.\d+)?")


def _extract_items(raw: Any) -> list[dict[str, Any]]:
    """Unwrap the various envelopes the detector may use."""
    if raw is None:
        return []
    if isinstance(raw, dict):
        for key in _PAYLOAD_KEYS:
            value = raw.get(key)
            if isinstance(value, list):
                return [item for item in value if isinstance(item, dict)]
        if any(key in raw for key in _BBOX_KEYS):
            return [raw]
        return []
    if isinstance(raw, (list, tuple)):
        return [item for item in raw if isinstance(item, dict)]
    return []


def _extract_bbox(item: dict[str, Any]) -> list[float] | None:
    raw = next((item[key] for key in _BBOX_KEYS if item.get(key) is not None), None)
    if isinstance(raw, dict):
        raw = [
            raw.get("x1", raw.get("x")),
            raw.get("y1", raw.get("y")),
            raw.get("x2"),
            raw.get("y2"),
        ]
    if not isinstance(raw, (list, tuple)) or len(raw) != 4:
        return None

    try:
        coords = [float(value) for value in raw]
    except (TypeError, ValueError):
        return None

    if not all(math.isfinite(value) for value in coords):
        return None
    return coords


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


def _parse_confidence(value: object) -> float:
    try:
        confidence = float(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return 0.0
    if not math.isfinite(confidence):
        return 0.0
    return max(0.0, min(1.0, confidence))


def _parse_price(value: object) -> float | None:
    """Accept numbers or human-formatted strings like ``1 250,50 ₽``."""
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        price = float(value)
        return price if math.isfinite(price) else None

    text = str(value).strip().replace("\u00a0", " ").replace(" ", "")
    text = text.replace(",", ".")
    match = _PRICE_RE.search(text)
    if match is None:
        return None
    try:
        price = float(match.group())
    except ValueError:
        return None
    return price if math.isfinite(price) else None


def _parse_year(value: object) -> int | None:
    """Accept ``1961``, ``"1961"`` or ``"1961 г."``."""
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        year = int(value)
    else:
        match = _YEAR_RE.search(str(value))
        if match is None:
            return None
        year = int(match.group())

    return year if 1800 <= year <= 2100 else None


def _clean_text(value: object, max_length: int) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    return text[:max_length]


def normalize_detections(raw: Any) -> list[RecognizedStamp]:
    """Map detector output to API schemas, skipping malformed entries."""
    stamps: list[RecognizedStamp] = []

    for item in _extract_items(raw):
        bbox = _extract_bbox(item)
        if bbox is None:
            continue

        metadata = item.get("metadata")
        if not isinstance(metadata, dict):
            metadata = {}

        def pick(key: str) -> Any:
            value = item.get(key)
            return metadata.get(key) if value is None else value

        confidence_raw = pick("confidence")
        if confidence_raw is None:
            confidence_raw = pick("score")

        stamps.append(
            RecognizedStamp(
                bbox=bbox,
                bbox_xywh=_xyxy_to_xywh(bbox),
                confidence=_parse_confidence(confidence_raw),
                stamp_id=_parse_uuid(pick("stamp_id")),
                name=_clean_text(pick("name"), 255),
                price=_parse_price(pick("price")),
                country=_clean_text(pick("country"), 100),
                year=_parse_year(pick("year")),
            )
        )

    return stamps


async def process_image(image_path: str) -> list[RecognizedStamp]:
    """Run detection off the event loop and normalise its output."""
    raw_detections = await asyncio.to_thread(detect_stamps, image_path)
    if settings.AI_CATALOG_ENABLED and raw_detections:

        def enrich():
            from app.ai.pipeline import enrich_detections
            from app.db.session import SessionLocal

            with SessionLocal() as db:
                return enrich_detections(
                    image_path,
                    raw_detections,
                    db,
                    min_similarity=settings.AI_MIN_SIMILARITY,
                )

        try:
            raw_detections = await asyncio.to_thread(enrich)
        except Exception:
            # Keep detection usable if catalogue/model/migration is unavailable.
            logging.getLogger(__name__).exception(
                "Catalogue enrichment failed; returning detection boxes"
            )
    return normalize_detections(raw_detections)
