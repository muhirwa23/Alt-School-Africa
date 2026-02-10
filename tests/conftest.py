import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.base_class import Base
from app.db.session import get_db
from app.main import app

# Use a separate SQLite database for tests
SQLALCHEMY_TEST_URL = "sqlite:///./test.db"
engine = create_engine(
    SQLALCHEMY_TEST_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session():
    """Create all tables before each test, drop after."""
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session):
    """FastAPI test client with test database injected."""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def register_user(client, name="Test User", email="test@example.com", password="password123", role="student"):
    """Helper to register a user and return the response."""
    return client.post("/auth/register", json={
        "name": name,
        "email": email,
        "password": password,
        "role": role
    })


def login_user(client, email="test@example.com", password="password123"):
    """Helper to login and return the access token."""
    response = client.post("/auth/login", data={
        "username": email,
        "password": password
    })
    return response.json()["access_token"]


def auth_header(token):
    """Helper to build auth header."""
    return {"Authorization": f"Bearer {token}"}
