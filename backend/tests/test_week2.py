import asyncio
import uuid

from app.services import ai_service


def test_process_image_normalises_detector_output(monkeypatch):
    stamp_id = uuid.uuid4()
    monkeypatch.setattr(
        ai_service,
        "detect_stamps",
        lambda _path: [
            {
                "bbox": [10, 20, 110, 140],
                "confidence": 0.95,
                "stamp_id": str(stamp_id),
                "name": "Тестовая марка",
                "price": 250.5,
            }
        ],
    )

    stamps = asyncio.run(ai_service.process_image("unused.png"))

    assert len(stamps) == 1
    assert stamps[0].bbox == [10.0, 20.0, 110.0, 140.0]
    assert stamps[0].bbox_xywh == [10.0, 20.0, 100.0, 120.0]
    assert stamps[0].confidence == 0.95
    assert stamps[0].stamp_id == stamp_id
    assert stamps[0].name == "Тестовая марка"
