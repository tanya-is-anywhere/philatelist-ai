from __future__ import annotations

import asyncio
import io
import uuid
import zipfile

import pytest
from app.ai import detector, embedder, pipeline, vector_search
from app.ai.prepare_dataset import prepare_dataset
from app.ai.seed_embeddings import read_manifest
from app.core.config import settings
from app.db.models import Stamp
from app.services import ai_service
from PIL import Image
from sqlalchemy.dialects import postgresql


def _dataset(tmp_path, *, bad_label=False, duplicates=False):
    archive = tmp_path / "input.zip"
    with zipfile.ZipFile(archive, "w") as z:
        z.writestr("obj.names", "stamp\n")
        for i in range(10):
            image = Image.new("RGB", (32, 32), (0 if duplicates else i * 20, 40, 50))
            raw = io.BytesIO()
            image.save(raw, format="PNG")
            z.writestr(f"images/source_{i}.png", raw.getvalue())
            label = (
                "0 nan 0.5 0.5 0.5\n" if bad_label and i == 0 else "0 0.5 0.5 0.5 0.5\n"
            )
            z.writestr(f"labels/source_{i}.txt", label)
        z.writestr("../../do-not-extract.txt", "ignored")
    return archive


def test_dataset_reproducible_disjoint_validated_split(tmp_path):
    archive = _dataset(tmp_path)
    a = prepare_dataset(archive, tmp_path / "a")
    assert a == prepare_dataset(archive, tmp_path / "b")
    assert a["images"] == a["boxes"] == 10
    train = {r["sha256"] for r in a["splits"]["train"]}
    val = {r["sha256"] for r in a["splits"]["val"]}
    assert len(train) == 8 and len(val) == 2 and not train & val
    assert not (tmp_path / "do-not-extract.txt").exists()
    with pytest.raises(ValueError, match="empty"):
        prepare_dataset(archive, tmp_path / "a")


@pytest.mark.parametrize("bad_label,duplicates", [(True, False), (False, True)])
def test_dataset_rejects_bad_boxes_or_duplicates(tmp_path, bad_label, duplicates):
    with pytest.raises(ValueError):
        prepare_dataset(
            _dataset(tmp_path, bad_label=bad_label, duplicates=duplicates),
            tmp_path / "out",
        )


@pytest.mark.parametrize(
    "vector", [[1.0], [0.0] * 384, [float("nan")] * 384, [float("inf")] * 384]
)
def test_search_rejects_invalid_embeddings(vector):
    with pytest.raises(ValueError):
        vector_search.validate_embedding(vector)


def test_search_uses_cosine_operator_and_threshold():
    class Result:
        id, name, price, country, year, distance = (
            uuid.uuid4(),
            "Reference",
            12.5,
            "USSR",
            1961,
            0.1,
        )

    class FakeSession:
        query = None

        def get_bind(self):
            class Bind:
                dialect = postgresql.dialect()

            return Bind()

        def execute(self, query):
            self.query = query
            return [Result()]

    db = FakeSession()
    result = vector_search.search_by_embedding(
        db, [1.0] * 384, top_k=3, min_similarity=0.8
    )
    query = str(db.query.compile(dialect=postgresql.dialect()))
    assert "<=>" in query and "<->" not in query
    assert "IS NOT NULL" in query and "LIMIT" in query
    assert result[0]["similarity"] == pytest.approx(0.9)
    assert result[0]["stamp_id"] == Result.id and result[0]["price"] == 12.5


def test_optional_embedding_column_roundtrips(db_session):
    stamp = Stamp(name="Reference", embedding=[1.0] + [0.0] * 383)
    db_session.add(stamp)
    db_session.commit()
    db_session.expire_all()
    assert len(db_session.get(Stamp, stamp.id).embedding) == 384


def test_detector_missing_weights_is_safe(monkeypatch):
    monkeypatch.setattr(settings, "YOLO_WEIGHTS", "")
    monkeypatch.setattr(detector, "_model", None)
    assert detector.predict("unused.png") == []


def test_detector_reuses_model_and_preserves_contract(monkeypatch, tmp_path):
    weights = tmp_path / "weights.pt"
    weights.touch()
    monkeypatch.setattr(settings, "YOLO_WEIGHTS", str(weights))

    class Box:
        xyxy, conf = [[1, 2, 9, 10]], [0.9]

    class Model:
        def __call__(self, path):
            class Result:
                boxes = [Box()]

            return [Result()]

    model = Model()
    monkeypatch.setattr(detector, "_model", model)
    assert detector._get_model() is model
    assert detector.detect_stamps("unused.png") == [
        {"bbox": [1.0, 2.0, 9.0, 10.0], "confidence": 0.9}
    ]


def test_pipeline_clamps_crops_and_attaches_only_matching_metadata(
    monkeypatch, tmp_path
):
    path = tmp_path / "image.jpg"
    Image.new("RGB", (20, 30)).save(path)
    seen = []

    def embedding(image):
        seen.append(image.size)
        return [1.0] * 384

    monkeypatch.setattr(pipeline, "get_embedding", embedding)
    monkeypatch.setattr(
        pipeline,
        "search_by_embedding",
        lambda *a, **k: [
            {
                "stamp_id": uuid.uuid4(),
                "name": "Reference",
                "price": 2.0,
                "similarity": 0.9,
            }
        ],
    )
    detections = [
        {"bbox": [-10, -10, 50, 50], "confidence": 0.7},
        {"bbox": [30, 40, 40, 50], "confidence": 0.6},
    ]
    result = pipeline.enrich_detections(str(path), detections, object())
    assert seen == [(20, 30)] and result[0]["name"] == "Reference"
    assert result[0]["bbox"] == detections[0]["bbox"] and "similarity" not in result[0]
    assert result[1] == detections[1] and "name" not in detections[0]


def test_pipeline_no_match_retains_detection(monkeypatch, tmp_path):
    path = tmp_path / "image.png"
    Image.new("RGB", (20, 20)).save(path)
    monkeypatch.setattr(pipeline, "get_embedding", lambda _: [1.0] * 384)
    monkeypatch.setattr(pipeline, "search_by_embedding", lambda *a, **k: [])
    detections = [{"bbox": [0, 0, 10, 10], "confidence": 0.8}]
    assert pipeline.enrich_detections(str(path), detections, object()) == detections


def test_enrichment_failure_keeps_detection_response(monkeypatch):
    monkeypatch.setattr(settings, "AI_CATALOG_ENABLED", True)
    monkeypatch.setattr(
        ai_service,
        "detect_stamps",
        lambda _: [{"bbox": [0, 0, 10, 10], "confidence": 0.8}],
    )

    def broken(*a, **k):
        raise RuntimeError("No embeddings yet")

    monkeypatch.setattr(pipeline, "enrich_detections", broken)
    result = asyncio.run(ai_service.process_image("unused.png"))
    assert (
        len(result) == 1 and result[0].confidence == 0.8 and result[0].stamp_id is None
    )


def test_seed_manifest_requires_real_ids_and_local_images(tmp_path):
    image = tmp_path / "reference.png"
    Image.new("RGB", (10, 10)).save(image)
    stamp_id = uuid.uuid4()
    manifest = tmp_path / "manifest.csv"
    manifest.write_text(f"stamp_id,image_path\n{stamp_id},reference.png\n")
    assert read_manifest(manifest) == [(stamp_id, image)]
    manifest.write_text(
        f"stamp_id,image_path\n{stamp_id},reference.png\n{stamp_id},reference.png\n"
    )
    with pytest.raises(ValueError, match="Duplicate"):
        read_manifest(manifest)


def test_embedding_normalizes_vector(monkeypatch):
    torch = pytest.importorskip("torch")

    class Model:
        def __call__(self, **kwargs):
            class Result:
                last_hidden_state = torch.ones((1, 2, 384))

            return Result()

    monkeypatch.setattr(embedder, "_load_model", lambda: (lambda **k: {}, Model()))
    vector = embedder.get_embedding(Image.new("RGB", (20, 20)))
    assert len(vector) == 384 and sum(v * v for v in vector) == pytest.approx(1.0)
