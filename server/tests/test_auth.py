import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_signup(client: AsyncClient, db_session):
    """
    Test user registration.
    """
    response = await client.post(
        "/api/1/auth/signup",
        json={
            "username": "newuser",
            "email": "new@example.com",
            "first_name": "New",
            "last_name": "User",
            "password": "newpassword123"
        }
    )
    # 201 Created is expected
    # Note: Depending on implementation, it might send an email or require verification.
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "new@example.com"
    assert data["username"] == "newuser"
    assert "id" in data

@pytest.mark.asyncio
async def test_signup_existing_email(client: AsyncClient, test_user):
    """
    Test registration with an existing email should fail.
    """
    response = await client.post(
        "/api/1/auth/signup",
        json={
            "username": "anotheruser",
            "email": test_user.email, # Use existing email
            "first_name": "Another",
            "last_name": "User",
            "password": "password123"
        }
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "User already exists"

@pytest.mark.asyncio
async def test_login_success(client: AsyncClient, test_user):
    """
    Test successful login.
    """
    response = await client.post(
        "/api/1/auth/login",
        json={
            "email": test_user.email,
            "password": "password123"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["email"] == test_user.email

@pytest.mark.asyncio
async def test_login_invalid_credentials(client: AsyncClient, test_user):
    """
    Test login with wrong password.
    """
    response = await client.post(
        "/api/1/auth/login",
        json={
            "email": test_user.email,
            "password": "wrongpassword"
        }
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid password"

@pytest.mark.asyncio
async def test_get_me(client: AsyncClient, auth_headers):
    """
    Test fetching current user profile.
    """
    response = await client.get("/api/1/auth/me", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test@example.com"
