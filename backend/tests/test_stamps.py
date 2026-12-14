import uuid

import pytest
from fastapi.testclient import TestClient


@pytest.fixture(scope="function")
def client_app():
    """Create a test client for stamps endpoints."""
    from fastapi.testclient import TestClient
    from app.main import app
    return TestClient(app)


def test_health_check(client_app: TestClient):
    response = client_app.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_list_stamps(client_app: TestClient):
    """Test listing stamps endpoint."""
    response = client_app.get("/api/v1/stamps/")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_get_stamp(client_app: TestClient):
    """Test getting a specific stamp by ID."""
    # Test that the endpoint exists and returns 404 for non-existent ID
    response = client_app.get("/api/v1/stamps/" + str(uuid.uuid4()))
    # May return 404 if stamp doesn't exist, but should not crash
    assert response.status_code in (200, 404)


def test_get_stamp_with_valid_id(client_app: TestClient):
    """Test getting a stamp with a valid UUID format ID."""
    # This tests the endpoint accepts UUID format
    response = client_app.get("/api/v1/stamps/" + str(uuid.UUID("00000000-0000-0000-0000-000000000000")))
    # May return 404 if stamp doesn't exist, but should not crash
    assert response.status_code in (200, 404)