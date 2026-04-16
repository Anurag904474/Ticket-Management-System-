import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from main import app
from database import Base, get_db
import models

# Use an in-memory SQLite database for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

def test_register_user():
    response = client.post(
        "/api/users/register",
        json={"username": "testuser", "email": "test@example.com", "password": "password123"}
    )
    assert response.status_code == 201
    assert response.json()["username"] == "testuser"
    assert "password" not in response.json()

def test_login_user():
    # Register first
    client.post(
        "/api/users/register",
        json={"username": "testuser", "email": "test@example.com", "password": "password123"}
    )
    # Login
    response = client.post(
        "/api/users/login",
        data={"username": "testuser", "password": "password123"}
    )
    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"

def test_create_ticket():
    client.post(
        "/api/users/register",
        json={"username": "testuser", "email": "test@example.com", "password": "password123"}
    )
    login_response = client.post(
        "/api/users/login",
        data={"username": "testuser", "password": "password123"}
    )
    token = login_response.json()["access_token"]
    
    # Create ticket
    response = client.post(
        "/api/tickets/",
        headers={"Authorization": f"Bearer {token}"},
        json={"title": "Test Ticket", "description": "This is a bug", "priority": "high"}
    )
    assert response.status_code == 201
    assert response.json()["title"] == "Test Ticket"
    assert response.json()["status"] == "open"
