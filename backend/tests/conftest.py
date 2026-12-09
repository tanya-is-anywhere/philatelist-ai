import uuid

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.main import app
from app.db.models import Base, User
from app.db.base import Base as Base2
from app.db.session import get_db, SessionLocal, engine as SessionEngine

# Use an in-memory SQLite database for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine: Engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function", autouse=True)
def db_session():
    """Create a fresh database session for each test."""
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    yield session
    session.close()
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function", autouse=True)
def client(db_session) -> TestClient:
    """Create a test client with a database session override."""
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture(scope="function")
def test_user(db_session) -> User:
    """Create a test user in the database."""
    user = User(
        email="test@example.com",
        hashed_password="$2b$12$Nz.zQLF.upOe3MLmPi6UuOnmQl.uGQ.zsS4lu8qZf8L.zZcTZVSOe",  # password: testpass
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture(scope="function")
def auth_token(client: TestClient, test_user: User) -> str:
    """Obtain an auth token for the test user."""
    response = client.post(
        "/api/v1/auth/login",
        json={"email": test_user.email, "password": "testpass"},
    )
    assert response.status_code == 200
    return response.json()["access_token"]
