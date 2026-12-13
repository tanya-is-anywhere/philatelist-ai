from __future__ import annotations

import asyncio
import uuid

import httpx
import pytest
from fastapi.testclient import TestClient

from app.core.config import settings
from app.db.models import Stamp
from app.services import ai_service, captcha_service


# ---------------------------------------------------------------------------
# AI service: extended detector payload -> Pydantic schemas
# ---------------------------------------------------------------------------


def test_normalize_extended_payload():
    stamp_id = uuid.uuid4()
    raw = {
        "stamps": [
            {
                "bbox": [10, 20, 110, 140],
                "confidence": "0.87",
                "stamp_id": str(stamp_id),
                "name": "  Гагарин  ",
                "price": "1 250,50 ₽",
                "country": " СССР ",
                "year": "1961 г.",
            }
        ]
    }

    stamps = ai_service.normalize_detections(raw)

    assert len(stamps) == 1
    stamp = stamps[0]
    assert stamp.bbox == [10.0, 20.0, 110.0, 140.0]
    assert stamp.bbox_xywh == [10.0, 20.0, 100.0, 120.0]
    assert stamp.confidence == pytest.approx(0.87)
    assert stamp.stamp_id == stamp_id
    assert stamp.name == "Гагарин"
    assert stamp.price == pytest.approx(1250.5)
    assert stamp.country == "СССР"
    assert stamp.year == 1961


def test_normalize_plain_yolo_boxes_and_metadata():
    raw = [
        {"box": [0, 0, 50, 50], "score": 1.5, "metadata": {"name": "Олимпиада", "year": 1980}},
        {"bbox": [1, 2, 3], "confidence": 0.5},  # malformed bbox -> skipped
        {"bbox": ["a", "b", "c", "d"], "confidence": 0.5},  # non-numeric -> skipped
        {"bbox": [5, 6, 7, 8], "confidence": -1, "price": "not a price"},
    ]

    stamps = ai_service.normalize_detections(raw)

    assert len(stamps) == 2
    assert stamps[0].name == "Олимпиада"
    assert stamps[0].year == 1980
    assert stamps[0].confidence == 1.0  # clamped
    assert stamps[1].confidence == 0.0  # clamped
    assert stamps[1].price is None


def test_normalize_handles_empty_and_invalid_envelopes():
    assert ai_service.normalize_detections(None) == []
    assert ai_service.normalize_detections([]) == []
    assert ai_service.normalize_detections({"unexpected": True}) == []


def test_process_image_delegates_to_detector(monkeypatch):
    monkeypatch.setattr(
        ai_service,
        "detect_stamps",
        lambda _path: [{"bbox": [0, 0, 10, 20], "name": "Марка"}],
    )

    stamps = asyncio.run(ai_service.process_image("unused.png"))

    assert len(stamps) == 1
    assert stamps[0].name == "Марка"


# ---------------------------------------------------------------------------
# hCaptcha service
# ---------------------------------------------------------------------------


class _FakeResponse:
    def __init__(self, payload: dict, status_error: bool = False) -> None:
        self._payload = payload
        self._status_error = status_error

    def raise_for_status(self) -> None:
        if self._status_error:
            raise httpx.HTTPError("boom")

    def json(self) -> dict:
        return self._payload


class _FakeAsyncClient:
    def __init__(self, payload: dict, status_error: bool = False) -> None:
        self.payload = payload
        self.status_error = status_error
        self.calls: list[tuple[str, dict]] = []

    def __call__(self, *args, **kwargs):  # allow monkeypatching the class
        return self

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc_info):
        return False

    async def post(self, url: str, data: dict | None = None):
        self.calls.append((url, data or {}))
        return _FakeResponse(self.payload, self.status_error)


def test_captcha_disabled_by_default(monkeypatch):
    monkeypatch.setattr(settings, "HCAPTCHA_ENABLED", False)
    assert asyncio.run(captcha_service.verify_captcha("")) is True


def test_captcha_success(monkeypatch):
    monkeypatch.setattr(settings, "HCAPTCHA_ENABLED", True)
    fake = _FakeAsyncClient({"success": True})
    monkeypatch.setattr(captcha_service.httpx, "AsyncClient", fake)

    assert asyncio.run(captcha_service.verify_captcha("token", remote_ip="1.2.3.4"))

    url, data = fake.calls[0]
    assert url == settings.HCAPTCHA_VERIFY_URL
    assert data["response"] == "token"
    assert data["remoteip"] == "1.2.3.4"


def test_captcha_rejected(monkeypatch):
    monkeypatch.setattr(settings, "HCAPTCHA_ENABLED", True)
    monkeypatch.setattr(
        captcha_service.httpx,
        "AsyncClient",
        _FakeAsyncClient({"success": False, "error-codes": ["invalid-input-response"]}),
    )
    assert asyncio.run(captcha_service.verify_captcha("bad")) is False


def test_captcha_fails_closed_on_transport_error(monkeypatch):
    monkeypatch.setattr(settings, "HCAPTCHA_ENABLED", True)

    def broken_client(*args, **kwargs):
        raise httpx.ConnectError("offline")

    monkeypatch.setattr(captcha_service.httpx, "AsyncClient", broken_client)
    assert asyncio.run(captcha_service.verify_captcha("token")) is False


def test_captcha_requires_token_when_enabled(monkeypatch):
    monkeypatch.setattr(settings, "HCAPTCHA_ENABLED", True)
    assert asyncio.run(captcha_service.verify_captcha("  ")) is False


# ---------------------------------------------------------------------------
# Catalogue: user profile and stamp endpoints
# ---------------------------------------------------------------------------


def _register_and_login(client: TestClient) -> tuple[str, dict[str, str]]:
    email = f"week3_{uuid.uuid4().hex[:10]}@example.com"
    password = "StrongPassword123"
    assert client.post(
        "/api/v1/auth/register", json={"email": email, "password": password}
    ).status_code == 201
    token = client.post(
        "/api/v1/auth/login", json={"email": email, "password": password}
    ).json()["access_token"]
    return email, {"Authorization": f"Bearer {token}"}


def _seed_stamps(db_session) -> list[Stamp]:
    stamps = [
        Stamp(name="Гагарин", country="СССР", year=1961, price=2500),
        Stamp(name="Олимпиада 80", country="СССР", year=1980, price=800),
        Stamp(name="Пушкин", country="Российская империя", year=1913, price=1200),
    ]
    db_session.add_all(stamps)
    db_session.commit()
    for stamp in stamps:
        db_session.refresh(stamp)
    return stamps


def test_users_me_returns_profile(client: TestClient):
    email, headers = _register_and_login(client)

    response = client.get("/api/v1/users/me", headers=headers)

    assert response.status_code == 200
    assert response.json()["email"] == email


def test_users_me_requires_token(client: TestClient):
    assert client.get("/api/v1/users/me").status_code == 401


def test_stamps_list_pagination_and_filters(client: TestClient, db_session):
    stamps = _seed_stamps(db_session)

    page = client.get("/api/v1/stamps", params={"limit": 2})
    assert page.status_code == 200
    body = page.json()
    assert body["total"] == 3
    assert body["limit"] == 2
    assert len(body["items"]) == 2

    second = client.get("/api/v1/stamps", params={"limit": 2, "offset": 2}).json()
    assert len(second["items"]) == 1

    by_search = client.get("/api/v1/stamps", params={"search": "Гагар"}).json()
    assert by_search["total"] == 1
    assert by_search["items"][0]["name"] == "Гагарин"

    by_country = client.get("/api/v1/stamps", params={"country": "СССР"}).json()
    assert by_country["total"] == 2

    by_year = client.get(
        "/api/v1/stamps", params={"year_from": 1950, "year_to": 1990}
    ).json()
    assert by_year["total"] == 2

    by_price = client.get(
        "/api/v1/stamps", params={"min_price": 1000, "max_price": 2000}
    ).json()
    assert by_price["total"] == 1
    assert by_price["items"][0]["id"] == str(stamps[2].id)

    sorted_desc = client.get("/api/v1/stamps", params={"sort": "-price"}).json()
    assert [item["name"] for item in sorted_desc["items"]] == [
        "Гагарин",
        "Пушкин",
        "Олимпиада 80",
    ]


def test_stamps_reject_invalid_filters(client: TestClient):
    bad_limit = client.get("/api/v1/stamps", params={"limit": 0})
    assert bad_limit.status_code == 422
    assert bad_limit.json()["detail"] == "Validation error"

    bad_sort = client.get("/api/v1/stamps", params={"sort": "unknown"})
    assert bad_sort.status_code == 400

    bad_range = client.get(
        "/api/v1/stamps", params={"min_price": 100, "max_price": 10}
    )
    assert bad_range.status_code == 400


def test_stamps_get_by_id(client: TestClient, db_session):
    stamps = _seed_stamps(db_session)

    found = client.get(f"/api/v1/stamps/{stamps[0].id}")
    assert found.status_code == 200
    assert found.json()["name"] == "Гагарин"

    missing = client.get(f"/api/v1/stamps/{uuid.uuid4()}")
    assert missing.status_code == 404
    assert missing.json()["detail"] == "Stamp not found"

    invalid = client.get("/api/v1/stamps/not-a-uuid")
    assert invalid.status_code == 422


# ---------------------------------------------------------------------------
# CSRF middleware
# ---------------------------------------------------------------------------


def test_csrf_endpoint_sets_cookie(client: TestClient):
    response = client.get("/api/v1/auth/csrf")

    assert response.status_code == 200
    body = response.json()
    assert body["csrf_token"]
    assert body["header_name"] == settings.CSRF_HEADER_NAME
    assert client.cookies.get(settings.CSRF_COOKIE_NAME) == body["csrf_token"]


def test_csrf_blocks_cookie_request_without_header(client: TestClient):
    client.get("/api/v1/auth/csrf")

    response = client.post(
        "/api/v1/auth/login",
        json={"email": "user@example.com", "password": "StrongPassword123"},
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "CSRF token is missing"


def test_csrf_allows_matching_header(client: TestClient):
    token = client.get("/api/v1/auth/csrf").json()["csrf_token"]

    response = client.post(
        "/api/v1/auth/login",
        json={"email": "user@example.com", "password": "StrongPassword123"},
        headers={settings.CSRF_HEADER_NAME: token},
    )

    # CSRF passed, so the request reached the endpoint and failed on credentials.
    assert response.status_code == 401


def test_csrf_skips_bearer_requests(client: TestClient):
    client.get("/api/v1/auth/csrf")

    response = client.post(
        "/api/v1/collection",
        json={"stamp_id": str(uuid.uuid4())},
        headers={"Authorization": "Bearer not-a-real-token"},
    )

    # CSRF skipped because the caller uses a header token; auth still rejects it.
    assert response.status_code == 401


# ---------------------------------------------------------------------------
# Global validation error handler
# ---------------------------------------------------------------------------


def test_validation_error_is_json_not_traceback(client: TestClient):
    response = client.post(
        "/api/v1/auth/register",
        json={"email": "not-an-email", "password": "short"},
    )

    assert response.status_code == 422
    body = response.json()
    assert body["detail"] == "Validation error"
    assert isinstance(body["errors"], list)
    assert body["errors"]
