"""Opt-in real YOLO + DINOv2 + PgVector + HTTP smoke test.

Requires AI_LIVE_POSTGRES_URL (empty philatelist_ai_test* database),
AI_LIVE_IMAGE, AI_LIVE_LABEL, AI_LIVE_WEIGHTS. Models may download weights.
This verifies plumbing on one known reference crop, not identification accuracy.
"""

from __future__ import annotations

import json
import os
import uuid
from pathlib import Path

import pytest
from app.ai import detector
from app.ai.embedder import _load_model, get_embedding
from app.core.config import settings
from app.db.base import Base
from app.db.models import Stamp
from PIL import Image, ImageOps
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import Session, sessionmaker

URL = os.environ.get("AI_LIVE_POSTGRES_URL")
pytestmark = pytest.mark.skipif(not URL, reason="Real-model smoke test is opt-in")


def test_real_models_postgres_and_recognize(monkeypatch, tmp_path):
    from app.db import session as db_module
    from app.main import app
    from fastapi.testclient import TestClient
    from sqlalchemy.engine import make_url

    assert make_url(URL).database.startswith("philatelist_ai_test")
    engine = create_engine(URL)
    assert not inspect(engine).get_table_names(), (
        "Requires an empty disposable test database"
    )
    with engine.begin() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
    Base.metadata.create_all(engine)
    image_path = Path(os.environ["AI_LIVE_IMAGE"])
    label = Path(os.environ["AI_LIVE_LABEL"]).read_text().splitlines()[0].split()
    x, y, w, h = map(float, label[1:])
    with Image.open(image_path) as source:
        image = ImageOps.exif_transpose(source).convert("RGB")
    crop = image.crop(
        (
            round((x - w / 2) * image.width),
            round((y - h / 2) * image.height),
            round((x + w / 2) * image.width),
            round((y + h / 2) * image.height),
        )
    )
    vector = get_embedding(crop)
    reference_id = uuid.uuid4()
    with Session(engine) as db:
        db.add(
            Stamp(
                id=reference_id,
                name="Synthetic catalogue fixture: first annotated crop",
                country="TEST ONLY",
                price=1.23,
                embedding=vector,
            )
        )
        db.commit()
    monkeypatch.setattr(db_module, "SessionLocal", sessionmaker(bind=engine))
    monkeypatch.setattr(settings, "YOLO_WEIGHTS", os.environ["AI_LIVE_WEIGHTS"])
    monkeypatch.setattr(settings, "AI_CATALOG_ENABLED", True)
    monkeypatch.setattr(settings, "AI_MIN_SIMILARITY", 0.8)
    monkeypatch.setattr(settings, "UPLOAD_DIR", str(tmp_path / "uploads"))
    monkeypatch.setattr(detector, "_model", None)
    with TestClient(app) as client:
        client.post(
            "/api/v1/auth/register",
            json={"email": "live_smoke@example.com", "password": "StrongPassword123"},
        )
        token = client.post(
            "/api/v1/auth/login",
            json={"email": "live_smoke@example.com", "password": "StrongPassword123"},
        ).json()["access_token"]
        with image_path.open("rb") as source:
            response = client.post(
                "/recognize",
                files={"file": (image_path.name, source, "image/jpeg")},
                headers={"Authorization": f"Bearer {token}"},
            )
    assert response.status_code == 200
    result = response.json()
    assert result["stamps"], result
    matched = [s for s in result["stamps"] if s["stamp_id"] == str(reference_id)]
    assert matched, result
    assert matched[0]["price"] == 1.23
    assert len(vector) == 384
    assert _load_model.cache_info().currsize == 1
    assert _load_model.cache_info().hits >= 1
    report_dir = os.environ.get("AI_TEST_REPORT_DIR")
    if report_dir:
        target = Path(report_dir)
        target.mkdir(parents=True, exist_ok=True)
        (target / "live_smoke.json").write_text(
            json.dumps(
                {
                    "purpose": "HTTP + real YOLO + real DINOv2 + real PgVector smoke test only",
                    "catalogue": "One synthetic fixture generated from the first ground-truth crop of this same photo. Not catalogue accuracy.",
                    "http_status": response.status_code,
                    "input_image": image_path.name,
                    "embedding_dimensions": len(vector),
                    "detections": len(result["stamps"]),
                    "matched_fixture_detections": len(matched),
                    "response": result,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    engine.dispose()
