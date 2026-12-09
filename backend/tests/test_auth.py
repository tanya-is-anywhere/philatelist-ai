import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_check():
    # Отправляем GET запрос на эндпоинт /health
    response = client.get("/health")
    
    # Проверяем, что статус ответа 200 (OK)
    assert response.status_code == 200
    
    # Проверяем, что тело ответа содержит статус "ok"
    assert response.json()["status"] == "ok"


def test_register():
    # Тестируем регистрацию нового пользователя
    response = client.post(
        "/api/v1/auth/register",
        json={"email": "testuser@example.com", "password": "testpass123"},
    )
    assert response.status_code == 201
    assert response.json().get("email") == "testuser@example.com"


def test_register_duplicate_email():
    # Регистрация с уже существующим email должна возвращать 400
    client.post(
        "/api/v1/auth/register",
        json={"email": "testuser@example.com", "password": "testpass123"},
    )
    response = client.post(
        "/api/v1/auth/register",
        json={"email": "testuser@example.com", "password": "differentpass"},
    )
    assert response.status_code == 400


def test_login():
    # Сначала зарегистрируем пользователя, затем войдем
    client.post(
        "/api/v1/auth/register",
        json={"email": "testuser2@example.com", "password": "testpass123"},
    )
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "testuser2@example.com", "password": "testpass123"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data or "refreshToken" in data


def test_login_wrong_password():
    # Неверный пароль должен возвращать 401
    client.post(
        "/api/v1/auth/register",
        json={"email": "testuser3@example.com", "password": "testpass123"},
    )
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "testuser3@example.com", "password": "wrongpassword"},
    )
    assert response.status_code == 401


def test_refresh_token():
    # Получить токены и проверить refresh endpoint
    client.post(
        "/api/v1/auth/register",
        json={"email": "testuser4@example.com", "password": "testpass123"},
    )
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": "testuser4@example.com", "password": "testpass123"},
    )
    access_token = login_resp.json()["access_token"]
    refresh_token = login_resp.json()["refresh_token"]
    
    # Обновление токенов
    resp = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": refresh_token},
    )
    assert resp.status_code == 200
    assert "access_token" in resp.json()