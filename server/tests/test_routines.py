import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_create_routine(client: AsyncClient, auth_headers):
    """
    Test creating a new routine.
    """
    response = await client.post(
        "/api/1/routines/",
        headers=auth_headers,
        json={
            "name": "Morning Routine",
            "days_of_week": [1, 2, 3, 4, 5]
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Morning Routine"
    assert set(data["days_of_week"]) == {1, 2, 3, 4, 5}
    assert "id" in data

@pytest.mark.asyncio
async def test_get_routines(client: AsyncClient, auth_headers):
    """
    Test retrieving all routines for a user.
    """
    # Create a routine first
    await client.post(
        "/api/1/routines/",
        headers=auth_headers,
        json={"name": "Test Routine", "days_of_week": [1]}
    )

    response = await client.get("/api/1/routines/", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    assert any(r["name"] == "Test Routine" for r in data)

@pytest.mark.asyncio
async def test_get_routine_by_id(client: AsyncClient, auth_headers):
    """
    Test retrieving a specific routine by ID.
    """
    # Create a routine
    create_res = await client.post(
        "/api/1/routines/",
        headers=auth_headers,
        json={"name": "Specific Routine", "days_of_week": [6, 7]}
    )
    routine_id = create_res.json()["id"]

    # Get it
    response = await client.get(f"/api/1/routines/{routine_id}", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == routine_id
    assert data["name"] == "Specific Routine"

@pytest.mark.asyncio
async def test_update_routine(client: AsyncClient, auth_headers):
    """
    Test updating a routine.
    """
    # Create
    create_res = await client.post(
        "/api/1/routines/",
        headers=auth_headers,
        json={"name": "Old Name", "days_of_week": [1]}
    )
    routine_id = create_res.json()["id"]

    # Update
    response = await client.put(
        f"/api/1/routines/{routine_id}",
        headers=auth_headers,
        json={"name": "New Name", "days_of_week": [1, 2]}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "New Name"
    assert set(data["days_of_week"]) == {1, 2}

@pytest.mark.asyncio
async def test_delete_routine(client: AsyncClient, auth_headers):
    """
    Test deleting a routine.
    """
    # Create
    create_res = await client.post(
        "/api/1/routines/",
        headers=auth_headers,
        json={"name": "To Delete", "days_of_week": [1]}
    )
    routine_id = create_res.json()["id"]

    # Delete
    response = await client.delete(f"/api/1/routines/{routine_id}", headers=auth_headers)
    assert response.status_code == 204

    # Verify gone
    get_res = await client.get(f"/api/1/routines/{routine_id}", headers=auth_headers)
    assert get_res.status_code == 404
