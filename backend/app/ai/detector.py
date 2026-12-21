"""Thin adapter around the YOLO detector maintained by the AI team.

Igor's module is expected to expose ``detect_stamps(image_path)`` and may
eventually return extra catalogue fields (``stamp_id``, ``name``, ``price``,
``country``, ``year``) in addition to ``bbox`` and ``confidence``.  This adapter
works both with that richer payload and with plain YOLO boxes, and degrades
gracefully until the trained weights arrive.
"""

from __future__ import annotations

import logging
from pathlib import Path
from threading import RLock
from typing import Any

from app.core.config import settings

logger = logging.getLogger(__name__)

_model: Any | None = None
_model_lock = RLock()


def _resolve_weights_path() -> Path | None:
    raw = settings.YOLO_WEIGHTS.strip()
    if not raw:
        return None

    path = Path(raw)
    if not path.is_absolute():
        path = settings.BASE_DIR / path
    return path if path.exists() else None


def _load_model() -> Any | None:
    global _model

    weights = _resolve_weights_path()
    if weights is None:
        logger.info("YOLO weights are not configured; no stamps will be detected")
        return None

    if _model is not None:
        return _model

    try:
        from ultralytics import YOLO
    except ImportError:
        logger.warning("ultralytics is not installed; install it to enable detection")
        return None

    _model = YOLO(str(weights))
    return _model


def _get_model() -> Any | None:
    with _model_lock:
        return _load_model()


def detect_stamps(image_path: str) -> list[dict[str, Any]]:
    """Detect stamps on an image and return normalised dictionaries.

    Returns an empty list when the model is not available or nothing was found.
    """
    model = _get_model()
    if model is None:
        return []

    # Ultralytics keeps mutable predictor state; serialize concurrent requests.
    with _model_lock:
        results = model(image_path)
    detections: list[dict[str, Any]] = []

    for result in results:
        boxes = getattr(result, "boxes", None)
        if boxes is None:
            continue

        for box in boxes:
            xyxy = getattr(box, "xyxy", None)
            if xyxy is None or len(xyxy) == 0:
                continue

            raw_bbox = xyxy[0]
            confidence = 0.0
            conf = getattr(box, "conf", None)
            if conf is not None and len(conf) > 0:
                confidence = float(conf[0])

            item: dict[str, Any] = {
                "bbox": [float(value) for value in raw_bbox],
                "confidence": confidence,
            }

            for key in ("stamp_id", "name", "price", "country", "year"):
                value = getattr(box, key, None)
                if value is not None:
                    item[key] = value

            detections.append(item)

    return detections


def predict(image_path: str) -> list[dict[str, Any]]:
    """Week-one compatibility alias for the backend wrapper."""
    return detect_stamps(image_path)
