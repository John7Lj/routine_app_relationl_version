import pytest
import asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from src.database.config import settings
from src.database.main_db import get_session
from main import app
from src.auth.utils import hash_password
from src.database.models import User
import uuid
from unittest.mock import MagicMock

# Use the existing DB URL
DB_URL = settings.DB_URL

@pytest.fixture(scope="function")
async def engine():
    """
    Create a new async engine for each test to ensure it uses the correct event loop.
    """
    engine = create_async_engine(DB_URL, echo=True)
    yield engine
    await engine.dispose()

@pytest.fixture(scope="function")
async def db_session(engine):
    """
    Creates a new database session for a test.
    Rolls back the transaction at the end of the test to ensure isolation.
    """
    connection = await engine.connect()
    transaction = await connection.begin()
    
    # Bind the session to the connection
    session = AsyncSession(bind=connection, expire_on_commit=False)
    
    yield session
    
    await session.close()
    await transaction.rollback()
    await connection.close()

@pytest.fixture(scope="function")
async def client(db_session):
    """
    Create a new FastAPI TestClient that uses the `db_session` fixture
    to override the `get_session` dependency.
    """
    async def override_get_session():
        yield db_session

    app.dependency_overrides[get_session] = override_get_session
    
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c
    
    app.dependency_overrides.clear()

@pytest.fixture(autouse=True)
def mock_external_services(monkeypatch):
    """
    Mock external services like Redis and Celery to avoid side effects during testing.
    """
    # Mock Redis blacklist check to always return False (not blacklisted)
    async def mock_check_blacklist(jti):
        return False
    
    # Patch where it is used in dependencies.py
    monkeypatch.setattr("src.auth.dependencies.check_in_blacklist", mock_check_blacklist)
    
    # Mock Celery task
    mock_task = MagicMock()
    mock_task.delay = MagicMock()
    
    # Patch where it is used in routes.py
    monkeypatch.setattr("src.auth.routes.bg_send_mail", mock_task)

@pytest.fixture(scope="function")
async def test_user(db_session):
    """
    Create a verified test user in the database.
    """
    user_data = {
        "id": uuid.uuid4(),
        "username": "testuser",
        "email": "test@example.com",
        "first_name": "Test",
        "last_name": "User",
        "password_hash": hash_password("password123"),
        "is_verified": True
    }
    user = User(**user_data)
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user

@pytest.fixture(scope="function")
async def auth_headers(client, test_user):
    """
    Return authentication headers for the test user.
    """
    response = await client.post(
        "/api/1/auth/login",
        json={"email": test_user.email, "password": "password123"}
    )
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
