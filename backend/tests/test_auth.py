import pytest
from fastapi.testclient import TestClient


def test_health_check(client: TestClient):
    # Отправляем GET запрос на эндпоинт /health
    response = client.get("/health")
    
    # Проверяем, что статус ответа 200 (OK)
    assert response.status_code == 200
    
    # Проверяем, что тело ответа содержит статус "ok" 
    # (если в твоем проекте возвращается другая структура, например {"status": "healthy"}, 
    # то поправь "ok" на нужное значение)
    assert response.json()["status"] == "ok"


@pytest.fixture(scope="function")
def client_app():
    """Create a test client for apps without conftest fixture."""
    from fastapi.testclient import TestClient
    from app.main import app
    return TestClient(app)


def test_register(client_app: TestClient):
    # Тестируем регистрацию нового пользователя
    response = client_app.post(
        "/api/v1/auth/register",
        json={"email": "testuser@example.com", "password": "testpass123"},
    )
    assert response.status_code == 201
    assert response.json().get("email") == "testuser@example.com"


def test_register_duplicate_email(client_app: TestClient):
    # Регистрация с уже существующим email должна возвращать 400
    response = client_app.post(
        "/api/v1/auth/register",
        json={"email": "testuser@example.com", "password": "testpass123"},
    )
    assert response.status_code == 201
    response = client_app.post(
        "/api/v1/auth/register",
        json={"email": "testuser@example.com", "password": "differentpass"},
    )
    assert response.status_code == 400


def test_login(client_app: TestClient):
    # Сначала зарегистрируем пользователя, затем войдем
    response = client_app.post(
        "/api/v1/auth/register",
        json={"email": "testuser2@example.com", "password": "testpass123"},
    )
    assert response.status_code == 201
    response = client_app.post(
        "/api/v1/auth/login",
        json={"email": "testuser2@example.com", "password": "testpass123"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data


def test_login_wrong_password(client_app: TestClient):
    # Неверный пароль должен возвращать 401
    response = client_app.post(
        "/api/v1/auth/register",
        json={"email": "testuser3@example.com", "password": "testpass123"},
    )
    response = client_app.post(
        "/api/v1/auth/login",
        json={"email": "testuser3@example.com", "password": "wrongpassword"},
    )
    assert response.status_code == 401


def test_refresh_token(client_app: TestClient):
    # Получить токены и проверить refresh endpoint
    response = client_app.post(
        "/api/v1/auth/register",
        json={"email": "testuser4@example.com", "password": "testpass123"},
    )
    login_resp = client_app.post(
        "/api/v1/auth/login",
        json={"email": "testuser4@example.com", "password": "testpass123"},
    )
    access_token = login_resp.json()["access_token"]
    refresh_token = login_resp.json()["refresh_token"]
    
    # Обновление токенов
    resp = client_app.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": refresh_token},
    )
    assert resp.status_code == 200
    assert "access_token" in resp.json()