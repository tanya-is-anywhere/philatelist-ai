"""Backend tasks from Victoria's week 5 plan (План №17)."""

from __future__ import annotations

import io
import uuid

import pytest
from fastapi.testclient import TestClient
from PIL import Image
from pydantic import ValidationError
from sqlalchemy import event
from sqlalchemy.orm import Session

from app.ai.seed_embeddings import read_manifest
from app.core.config import Settings, settings
from app.core.rate_limit import reset_rate_limits
from app.db.models import Collection, RefreshSession, Stamp, User
from app.main import app
from app.utils.file_handler import save_upload_image
from app.utils.parser import parse_stamp_file


def _register_and_login(client: TestClient, email: str, password: str = "StrongPassword123"):
    response = client.post(
        "/api/v1/auth/register", json={"email": email, "password": password}
    )
    assert response.status_code == 201, response.text
    login = client.post(
        "/api/v1/auth/login", json={"email": email, "password": password}
    )
    assert login.status_code == 200, login.text
    return login.json()


def _seed_stamps(db_session: Session, count: int = 3) -> list[Stamp]:
    stamps = [
        Stamp(name=f"Марка {index}", country="СССР", year=1961 + index, price=100 * index)
        for index in range(1, count + 1)
    ]
    db_session.add_all(stamps)
    db_session.commit()
    for stamp in stamps:
        db_session.refresh(stamp)
    return stamps


def _png_bytes() -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", (8, 8), color="red").save(buffer, format="PNG")
    return buffer.getvalue()


# ---------------------------------------------------------------------------
# Задача 7: контракт /login
# ---------------------------------------------------------------------------


def test_token_response_includes_user(client: TestClient):
    body = _register_and_login(client, "login_contract@example.com")

    assert body["user"]["email"] == "login_contract@example.com"
    assert body["user"]["is_active"] is True
    uuid.UUID(body["user"]["id"])

    refreshed = client.post(
        "/api/v1/auth/refresh", json={"refresh_token": body["refresh_token"]}
    )
    assert refreshed.status_code == 200
    assert refreshed.json()["user"]["id"] == body["user"]["id"]


# ---------------------------------------------------------------------------
# Задача 5: logout
# ---------------------------------------------------------------------------


def test_logout_revokes_refresh_session(client: TestClient):
    tokens = _register_and_login(client, "logout@example.com")

    response = client.post(
        "/api/v1/auth/logout", json={"refresh_token": tokens["refresh_token"]}
    )
    assert response.status_code == 200
    assert response.json() == {"logged_out": True}

    rotated = client.post(
        "/api/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]}
    )
    assert rotated.status_code == 401

    # Повторный logout идемпотентен.
    again = client.post(
        "/api/v1/auth/logout", json={"refresh_token": tokens["refresh_token"]}
    )
    assert again.status_code == 200


# ---------------------------------------------------------------------------
# Задача 4: сброс пароля
# ---------------------------------------------------------------------------


def test_password_reset_request_does_not_reveal_accounts(client: TestClient):
    unknown = client.post(
        "/api/v1/auth/password-reset", json={"email": "nobody@example.com"}
    )
    assert unknown.status_code == 200
    assert not unknown.json().get("reset_token")
    assert not unknown.json().get("reset_url")

    _register_and_login(client, "reset_request@example.com")
    known = client.post(
        "/api/v1/auth/password-reset", json={"email": "reset_request@example.com"}
    )
    assert known.status_code == 200
    assert known.json()["reset_token"]
    assert known.json()["reset_url"].endswith("/reset-password?token=" + known.json()["reset_token"])


def test_password_reset_confirm_updates_password_and_revokes_sessions(client: TestClient):
    tokens = _register_and_login(client, "reset_flow@example.com")
    reset = client.post(
        "/api/v1/auth/password-reset", json={"email": "reset_flow@example.com"}
    ).json()
    token = reset["reset_token"]

    bad = client.post(
        "/api/v1/auth/password-reset/confirm",
        json={"token": "not-a-valid-token", "new_password": "NewStrongPassword123"},
    )
    assert bad.status_code == 400

    confirmed = client.post(
        "/api/v1/auth/password-reset/confirm",
        json={"token": token, "new_password": "NewStrongPassword123"},
    )
    assert confirmed.status_code == 200

    # Одноразовый токен нельзя использовать повторно.
    reused = client.post(
        "/api/v1/auth/password-reset/confirm",
        json={"token": token, "new_password": "AnotherPassword123"},
    )
    assert reused.status_code == 400

    # Старые refresh-сессии отозваны, старый пароль не работает.
    old_session = client.post(
        "/api/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]}
    )
    assert old_session.status_code == 401
    assert client.post(
        "/api/v1/auth/login",
        json={"email": "reset_flow@example.com", "password": "StrongPassword123"},
    ).status_code == 401
    assert client.post(
        "/api/v1/auth/login",
        json={"email": "reset_flow@example.com", "password": "NewStrongPassword123"},
    ).status_code == 200


# ---------------------------------------------------------------------------
# Задача 6: rate limiting
# ---------------------------------------------------------------------------


def test_rate_limits_return_429(client: TestClient, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(settings, "RATE_LIMIT_ENABLED", True)
    monkeypatch.setattr(settings, "RATE_LIMIT_LOGIN", 2)
    monkeypatch.setattr(settings, "RATE_LIMIT_REGISTER", 1)
    monkeypatch.setattr(settings, "RATE_LIMIT_RECOGNIZE", 1)
    monkeypatch.setattr(settings, "RATE_LIMIT_PASSWORD_RESET", 1)
    reset_rate_limits()

    payload = {"email": "limit@example.com", "password": "StrongPassword123"}
    assert client.post("/api/v1/auth/register", json=payload).status_code == 201
    assert client.post("/api/v1/auth/register", json=payload).status_code == 429

    assert client.post("/api/v1/auth/login", json=payload).status_code == 200
    assert client.post("/api/v1/auth/login", json=payload).status_code == 200
    assert client.post("/api/v1/auth/login", json=payload).status_code == 429

    assert client.post("/api/v1/auth/password-reset", json={"email": "limit@example.com"}).status_code == 200
    assert client.post("/api/v1/auth/password-reset", json={"email": "limit@example.com"}).status_code == 429

    token = client.post("/api/v1/auth/login", json=payload)
    # Лимит логина уже исчерпан — проверяем /recognize отдельным сбросом счётчиков.
    reset_rate_limits()
    token = client.post("/api/v1/auth/login", json=payload).json()["access_token"]
    image = {"file": ("stamp.png", _png_bytes(), "image/png")}
    headers = {"Authorization": f"Bearer {token}"}
    assert client.post("/recognize", files=image, headers=headers).status_code != 429
    assert client.post("/recognize", files=image, headers=headers).status_code == 429
    reset_rate_limits()


# ---------------------------------------------------------------------------
# Задачи 8, 9, 12, 13: сервис коллекции, пагинация, сортировка, N+1
# ---------------------------------------------------------------------------


def test_collection_pagination_sort_and_no_n_plus_one(
    client: TestClient, db_session: Session
):
    stamps = _seed_stamps(db_session, 3)
    tokens = _register_and_login(client, "collection@example.com")
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}

    for stamp in stamps:
        response = client.post(
            "/api/v1/collection", json={"stamp_id": str(stamp.id)}, headers=headers
        )
        assert response.status_code == 201

    statements: list[str] = []

    def before_cursor_execute(_conn, _cursor, statement, _parameters, _context, _executemany):
        statements.append(statement)

    event.listen(db_session.bind, "before_cursor_execute", before_cursor_execute)
    try:
        page = client.get(
            "/api/v1/collection",
            params={"limit": 2, "offset": 0, "sort": "name"},
            headers=headers,
        )
    finally:
        event.remove(db_session.bind, "before_cursor_execute", before_cursor_execute)

    assert page.status_code == 200
    body = page.json()
    assert body["total"] == 3
    assert body["limit"] == 2
    assert body["offset"] == 0
    assert [item["stamp"]["name"] for item in body["items"]] == ["Марка 1", "Марка 2"]
    # 1 users (get_current_user) + 1 count + 1 items + 1 selectinload stamp;
    # число запросов не растёт с количеством записей (нет N+1).
    assert len(statements) <= 4, statements

    second = client.get(
        "/api/v1/collection",
        params={"limit": 2, "offset": 2, "sort": "-name"},
        headers=headers,
    ).json()
    assert second["total"] == 3
    assert [item["stamp"]["name"] for item in second["items"]] == ["Марка 1"]

    assert client.get(
        "/api/v1/collection", params={"sort": "unknown"}, headers=headers
    ).status_code == 400
    assert client.get(
        "/api/v1/collection", params={"limit": 0}, headers=headers
    ).status_code == 422


def test_collection_service_errors_and_ownership(
    client: TestClient, db_session: Session
):
    stamp = _seed_stamps(db_session, 1)[0]
    owner = _register_and_login(client, "owner@example.com")["access_token"]
    other = _register_and_login(client, "other@example.com")["access_token"]
    owner_headers = {"Authorization": f"Bearer {owner}"}
    other_headers = {"Authorization": f"Bearer {other}"}

    created = client.post(
        "/api/v1/collection", json={"stamp_id": str(stamp.id)}, headers=owner_headers
    )
    assert created.status_code == 201
    item_id = created.json()["id"]

    duplicate = client.post(
        "/api/v1/collection", json={"stamp_id": str(stamp.id)}, headers=owner_headers
    )
    assert duplicate.status_code == 409

    missing = client.post(
        "/api/v1/collection", json={"stamp_id": str(uuid.uuid4())}, headers=owner_headers
    )
    assert missing.status_code == 404

    assert client.delete(f"/api/v1/collection/{item_id}", headers=other_headers).status_code == 404
    assert client.delete(f"/api/v1/collection/{item_id}", headers=owner_headers).status_code == 200
    assert client.get("/api/v1/collection", headers=owner_headers).json()["total"] == 0


# ---------------------------------------------------------------------------
# Задача 10: CORS и лимиты загрузки
# ---------------------------------------------------------------------------


def test_cors_origins_are_configurable(client: TestClient, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(settings, "CORS_ORIGINS", "https://app.example.com, https://admin.example.com")
    assert settings.CORS_ORIGINS_LIST == [
        "https://app.example.com",
        "https://admin.example.com",
    ]

    preflight = client.options(
        "/api/v1/collection",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "POST",
        },
    )
    assert preflight.headers["access-control-allow-origin"] == "http://localhost:5173"


def test_file_handler_validates_content_type_and_size(
    monkeypatch: pytest.MonkeyPatch, tmp_path
):
    import asyncio

    from fastapi import UploadFile

    monkeypatch.setattr(settings, "UPLOAD_DIR", str(tmp_path))
    monkeypatch.setattr(settings, "MAX_UPLOAD_SIZE_MB", 1)

    class _File(UploadFile):
        def __init__(self, data: bytes, content_type: str, filename: str = "stamp.png"):
            super().__init__(
                file=io.BytesIO(data),
                filename=filename,
                headers={"content-type": content_type},
            )

    def save(file: UploadFile):
        return asyncio.run(save_upload_image(file))

    valid = save(_File(_png_bytes(), "image/png"))
    assert valid.exists()

    with pytest.raises(ValueError, match="Unsupported content type"):
        save(_File(_png_bytes(), "application/octet-stream"))

    with pytest.raises(ValueError, match="Unsupported image format"):
        save(_File(_png_bytes(), "image/png", filename="stamp.gif"))

    with pytest.raises(ValueError, match="too large"):
        save(_File(b"x" * (1024 * 1024 + 1), "image/png"))

    with pytest.raises(ValueError, match="not a valid image"):
        save(_File(b"not-a-real-image", "image/png"))

    assert list(tmp_path.glob("*.png")) == [valid]


# ---------------------------------------------------------------------------
# Задача 11: защита /recognize
# ---------------------------------------------------------------------------


def test_recognize_requires_authentication(client: TestClient):
    image = {"file": ("stamp.png", _png_bytes(), "image/png")}
    assert client.post("/recognize", files=image).status_code == 401
    assert client.post("/api/v1/recognize", files=image).status_code == 401

    token = _register_and_login(client, "recognize@example.com")["access_token"]
    response = client.post(
        "/recognize", files=image, headers={"Authorization": f"Bearer {token}"}
    )
    # Авторизация пройдена: дальше валидация/обработка файла, но не 401.
    assert response.status_code != 401


# ---------------------------------------------------------------------------
# Задача 14: Swagger Authorize через HTTPBearer
# ---------------------------------------------------------------------------


def test_openapi_uses_http_bearer():
    security = app.openapi()["components"]["securitySchemes"]
    assert any(
        scheme.get("type") == "http" and scheme.get("scheme") == "bearer"
        for scheme in security.values()
    )
    assert not any(scheme.get("type") == "oauth2" for scheme in security.values())


# ---------------------------------------------------------------------------
# Задача 15: парсер цены с пробелами
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("1 250,50", 1250.50),
        ("1\u00a0250,50", 1250.50),
        ("1\u202f250,50", 1250.50),
        ("250,50", 250.50),
        ("1200", 1200.0),
    ],
)
def test_parser_handles_spaces_in_price(tmp_path, raw: str, expected: float):
    path = tmp_path / "stamp.txt"
    path.write_text(
        f"Порядковый номер: 1\n"
        f"Ссылка на страницу марки: https://example.com/1\n"
        f"Цена чистой марки в рублях: {raw}\n",
        encoding="utf-8",
    )
    result = parse_stamp_file(path)
    assert result["price"] == pytest.approx(expected)


# ---------------------------------------------------------------------------
# Задача 16: секреты по умолчанию
# ---------------------------------------------------------------------------


def test_default_secrets_are_rejected_when_required():
    with pytest.raises(ValidationError, match="значения по умолчанию"):
        Settings(REQUIRE_SECURE_SECRETS=True, _env_file=None)
    safe = Settings(
        REQUIRE_SECURE_SECRETS=True,
        JWT_SECRET="unique_jwt_secret_value",
        DB_PASSWORD="unique_db_password_value",
        _env_file=None,
    )
    assert safe.JWT_SECRET == "unique_jwt_secret_value"


# ---------------------------------------------------------------------------
# Задача 2: согласованный формат манифеста UUID → изображение
# ---------------------------------------------------------------------------


def test_seed_manifest_dry_run_format(tmp_path):
    stamp_id = uuid.uuid4()
    image_path = tmp_path / "12345"
    Image.new("RGB", (8, 8)).save(image_path, format="PNG")
    manifest = tmp_path / "manifest.csv"
    manifest.write_text(
        f"stamp_id,image_path\n{stamp_id},12345\n", encoding="utf-8-sig"
    )
    assert read_manifest(manifest) == [(stamp_id, image_path)]

    manifest.write_text("uuid,file\n1,2\n", encoding="utf-8")
    with pytest.raises(ValueError, match="CSV columns"):
        read_manifest(manifest)

    manifest.write_text(
        f"stamp_id,image_path\n{stamp_id},12345\n{stamp_id},12345\n", encoding="utf-8"
    )
    with pytest.raises(ValueError, match="Duplicate stamp ID"):
        read_manifest(manifest)
