import pytest
from httpx import AsyncClient
import uuid

@pytest.mark.asyncio
async def test_create_task_for_routine(client: AsyncClient, auth_headers):
    """
    Test creating a task associated with a routine.
    """
    # Create routine first
    routine_res = await client.post(
        "/api/1/routines/",
        headers=auth_headers,
        json={"name": "Task Routine", "days_of_week": [1, 2, 3]}
    )
    routine_id = routine_res.json()["id"]

    # Create task
    response = await client.post(
        f"/api/1/tasks/routines/{routine_id}/tasks",
        headers=auth_headers,
        json={"name": "Do Pushups"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Do Pushups"
    assert data["routine_id"] == routine_id
    assert "id" in data

@pytest.mark.asyncio
async def test_get_daily_tasks(client: AsyncClient, auth_headers):
    """
    Test retrieving daily tasks.
    """
    # Create routine and task
    routine_res = await client.post(
        "/api/1/routines/",
        headers=auth_headers,
        json={"name": "Daily Routine", "days_of_week": [1, 2, 3, 4, 5, 6, 7]} # Every day to ensure it shows up
    )
    routine_id = routine_res.json()["id"]
    
    await client.post(
        f"/api/1/tasks/routines/{routine_id}/tasks",
        headers=auth_headers,
        json={"name": "Daily Task"}
    )

    # Get daily tasks
    response = await client.get("/api/1/tasks/daily", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    # Check if our routine is in the list
    found_routine = False
    for item in data:
        if item["routine"]["id"] == routine_id:
            found_routine = True
            assert len(item["tasks"]) >= 1
            assert any(t["name"] == "Daily Task" for t in item["tasks"])
    assert found_routine

@pytest.mark.asyncio
async def test_complete_task(client: AsyncClient, auth_headers):
    """
    Test completing a task.
    """
     # Create routine and task
    routine_res = await client.post(
        "/api/1/routines/",
        headers=auth_headers,
        json={"name": "Completion Routine", "days_of_week": [1, 2, 3, 4, 5, 6, 7]}
    )
    routine_id = routine_res.json()["id"]
    
    task_res = await client.post(
        f"/api/1/tasks/routines/{routine_id}/tasks",
        headers=auth_headers,
        json={"name": "Complete Me"}
    )
    task_id = task_res.json()["id"]

    # Complete it
    response = await client.post(
        "/api/1/tasks/complete",
        headers=auth_headers,
        json={"task_id": task_id}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["task_id"] == task_id

    # Verify it shows as completed in daily view
    daily_res = await client.get("/api/1/tasks/daily", headers=auth_headers)
    data = daily_res.json()
    for item in data:
        if item["routine"]["id"] == routine_id:
            for t in item["tasks"]:
                if t["id"] == task_id:
                     assert t["completed"] == True

@pytest.mark.asyncio
async def test_undo_complete_task(client: AsyncClient, auth_headers):
    """
    Test undoing a task completion.
    """
     # Create routine and task
    routine_res = await client.post(
        "/api/1/routines/",
        headers=auth_headers,
        json={"name": "Undo Routine", "days_of_week": [1, 2, 3, 4, 5, 6, 7]}
    )
    routine_id = routine_res.json()["id"]
    
    task_res = await client.post(
        f"/api/1/tasks/routines/{routine_id}/tasks",
        headers=auth_headers,
        json={"name": "Undo Me"}
    )
    task_id = task_res.json()["id"]

    # Complete it first
    await client.post(
        "/api/1/tasks/complete",
        headers=auth_headers,
        json={"task_id": task_id}
    )

    # Undo complete
    response = await client.delete(
        f"/api/1/tasks/{task_id}/complete",
        headers=auth_headers
    )
    assert response.status_code == 204

     # Verify it shows as NOT completed in daily view
    daily_res = await client.get("/api/1/tasks/daily", headers=auth_headers)
    data = daily_res.json()
    for item in data:
        if item["routine"]["id"] == routine_id:
            for t in item["tasks"]:
                if t["id"] == task_id:
                     assert t["completed"] == False
