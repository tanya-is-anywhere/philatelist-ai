"""Optional real-pgvector integration test.

AI_TEST_POSTGRES_URL must point to an EMPTY disposable database whose name starts
with philatelist_ai_test. No application database is ever used implicitly.
"""

from __future__ import annotations

import asyncio
import os
import uuid
from pathlib import Path

import pytest
from app.ai import pipeline, seed_embeddings, vector_search
from app.core.config import settings
from app.db.models import Stamp
from app.services import ai_service
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import Session, sessionmaker

URL = os.environ.get("AI_TEST_POSTGRES_URL")
pytestmark = pytest.mark.skipif(
    not URL, reason="Set AI_TEST_POSTGRES_URL to a disposable empty pgvector database"
)


def test_pgvector_migration_search_seed_and_service(monkeypatch, tmp_path):
    from alembic import command
    from alembic.config import Config
    from PIL import Image
    from sqlalchemy.engine import make_url

    url = make_url(URL)
    assert url.database.startswith("philatelist_ai_test"), (
        "Refusing a non-test database"
    )
    engine = create_engine(URL)
    assert not inspect(engine).get_table_names(), "Test database must be empty"
    monkeypatch.setattr(settings, "DB_USER", url.username)
    monkeypatch.setattr(settings, "DB_PASSWORD", url.password or "")
    monkeypatch.setattr(settings, "DB_HOST", url.host)
    monkeypatch.setattr(settings, "DB_PORT", str(url.port or 5432))
    monkeypatch.setattr(settings, "DB_NAME", url.database)
    config = Config(str(Path(__file__).parents[1] / "alembic.ini"))
    config.set_main_option(
        "script_location", str(Path(__file__).parents[1] / "alembic")
    )
    command.upgrade(config, "20261208_0003")
    legacy_id = uuid.uuid4()
    with engine.begin() as conn:
        conn.execute(
            text("INSERT INTO stamps (id,name) VALUES (:id,:name)"),
            {"id": legacy_id, "name": "Before AI migration"},
        )
    command.upgrade(config, "head")
    with Session(engine) as db:
        assert db.get(Stamp, legacy_id).name == "Before AI migration"
        assert db.get(Stamp, legacy_id).embedding is None
        assert vector_search.search_by_embedding(db, [1.0] + [0.0] * 383) == []
    command.downgrade(config, "20261208_0003")
    with engine.connect() as conn:
        assert (
            conn.scalar(text("SELECT name FROM stamps WHERE id=:id"), {"id": legacy_id})
            == "Before AI migration"
        )
        assert (
            conn.scalar(
                text("SELECT count(*) FROM pg_extension WHERE extname='vector'")
            )
            == 1
        )
    command.upgrade(config, "head")
    exact, opposite, orthogonal = uuid.uuid4(), uuid.uuid4(), uuid.uuid4()
    with Session(engine) as db:
        db.add_all(
            [
                Stamp(
                    id=exact,
                    name="Synthetic reference A",
                    price=12.5,
                    country="Test",
                    year=2000,
                ),
                Stamp(
                    id=opposite,
                    name="Synthetic reference B",
                    embedding=[-1.0] + [0.0] * 383,
                ),
                Stamp(
                    id=orthogonal,
                    name="Synthetic reference C",
                    embedding=[0.0, 1.0] + [0.0] * 382,
                ),
            ]
        )
        db.commit()
    factory = sessionmaker(bind=engine)
    monkeypatch.setattr(seed_embeddings, "SessionLocal", factory)
    monkeypatch.setattr(seed_embeddings, "get_embedding", lambda _: [1.0] + [0.0] * 383)
    image = tmp_path / "reference.png"
    Image.new("RGB", (40, 40)).save(image)
    manifest = tmp_path / "manifest.csv"
    manifest.write_text(f"stamp_id,image_path\n{exact},reference.png\n")
    assert seed_embeddings.seed(manifest)["written"] == 0
    assert seed_embeddings.seed(manifest, apply=True)["written"] == 1
    assert seed_embeddings.seed(manifest, apply=True)["already_present"] == 1
    with Session(engine) as db:
        matches = vector_search.search_by_embedding(
            db, [1.0] + [0.0] * 383, min_similarity=0.8
        )
        assert len(matches) == 1 and matches[0]["stamp_id"] == exact
        assert matches[0]["price"] == 12.5 and matches[0][
            "similarity"
        ] == pytest.approx(1.0)
        all_matches = vector_search.search_by_embedding(
            db, [1.0] + [0.0] * 383, min_similarity=-1, top_k=3
        )
        assert [m["stamp_id"] for m in all_matches] == [exact, orthogonal, opposite]
    from app.db import session as db_module

    monkeypatch.setattr(db_module, "SessionLocal", factory)
    monkeypatch.setattr(settings, "AI_CATALOG_ENABLED", True)
    monkeypatch.setattr(pipeline, "get_embedding", lambda _: [1.0] + [0.0] * 383)
    monkeypatch.setattr(
        ai_service,
        "detect_stamps",
        lambda _: [{"bbox": [0, 0, 20, 20], "confidence": 0.9}],
    )
    result = asyncio.run(ai_service.process_image(str(image)))
    assert result[0].stamp_id == exact and result[0].name == "Synthetic reference A"
    assert result[0].price == 12.5 and result[0].bbox == [0, 0, 20, 20]
    engine.dispose()
