from fastapi.testclient import TestClient
from app.main import app
import random
import string

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_register_user():
    # Генерируем случайный email, чтобы тест можно было запускать много раз
    random_email = "".join(random.choices(string.ascii_lowercase, k=10)) + "@example.com"
    response = client.post(
        "/api/v1/auth/register",
        json={"email": random_email, "password": "StrongPassword123"}
    )
    # Ожидаем 200 или 201 в зависимости от реализации Виктории
    assert response.status_code in [200, 201]
    assert response.json()["email"] == random_email

def test_login_user():
    # Сначала регистрируем пользователя
    email = "login_test@example.com"
    password = "StrongPassword123"
    client.post("/api/v1/auth/register", json={"email": email, "password": password})
    
    # Пытаемся залогиниться
    response = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password}
    )
    assert response.status_code == 200
    assert "access_token" in response.json()