from __future__ import annotations

import random
import string

from fastapi.testclient import TestClient


def _random_email(prefix: str = "user") -> str:
    suffix = "".join(random.choices(string.ascii_lowercase, k=10))
    return f"{prefix}_{suffix}@example.com"


def _register(client: TestClient, email: str, password: str = "StrongPassword123"):
    return client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password},
    )


def _login(client: TestClient, email: str, password: str = "StrongPassword123"):
    return client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )


def test_health_check(client: TestClient):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_register_user(client: TestClient):
    email = _random_email("register")
    response = _register(client, email)
    assert response.status_code == 201
    body = response.json()
    assert body["email"] == email
    assert body["is_active"] is True
    assert "hashed_password" not in body


def test_register_duplicate_email(client: TestClient):
    email = _random_email("duplicate")
    assert _register(client, email).status_code == 201
    response = _register(client, email)
    assert response.status_code == 400
    assert response.json()["detail"] == "User with this email already exists"


def test_login_user(client: TestClient):
    email = _random_email("login")
    assert _register(client, email).status_code == 201

    response = _login(client, email)
    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]
    assert body["refresh_token"]


def test_login_wrong_password(client: TestClient):
    email = _random_email("wrongpass")
    assert _register(client, email).status_code == 201

    response = _login(client, email, password="DefinitelyWrong123")
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"


def test_refresh_rotates_token(client: TestClient):
    email = _random_email("refresh")
    assert _register(client, email).status_code == 201
    tokens = _login(client, email).json()

    rotated = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": tokens["refresh_token"]},
    )
    assert rotated.status_code == 200
    assert rotated.json()["refresh_token"] != tokens["refresh_token"]

    reused = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": tokens["refresh_token"]},
    )
    assert reused.status_code == 401
