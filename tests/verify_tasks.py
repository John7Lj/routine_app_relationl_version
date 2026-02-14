import requests, datetime
import uuid

BASE_URL = "http://localhost:8081"

def run_verification():
    # 1. Register/Login
    unique_str = str(uuid.uuid4())[:8]
    email = f"test_{unique_str}@example.com"
    password = "password123"
    
    # Register
    print(f"Registering user: {email}")
    resp = requests.post(f"{BASE_URL}/api/1/auth/signup", json={
        "username": f"user_{unique_str}",
        "first_name": "Test",
        "last_name": "User",
        "email": email,
        "password": password
    })
    if resp.status_code != 201:
        print(f"Registration failed/User exists ({resp.status_code}), trying login...")

    # Login
    resp = requests.post(f"{BASE_URL}/api/1/auth/login", data={"username": email, "password": password})
    if resp.status_code != 200:
        print(f"Login failed: {resp.text}")
        return
        
    token = resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    print("Logged in successfully.")

    # 2. Create Routine (Active Today)
    # Get current day 1-7 (Mon-Sun)
    day_map = {0: 1, 1: 2, 2: 3, 3: 4, 4: 5, 5: 6, 6: 7}
    today_num = day_map[datetime.datetime.now().weekday()]
    
    routine_data = {
        "name": f"Test Routine {unique_str}",
        "days_of_week": [today_num]
    }
    
    print(f"Creating routine active for day: {today_num}")
    resp = requests.post(f"{BASE_URL}/api/1/routines/", json=routine_data, headers=headers)
    if resp.status_code != 201:
        print(f"Failed to create routine: {resp.text}")
        return
        
    routine_id = resp.json()["id"]
    print(f"Routine created: {routine_id}")

    # 3. Create Task
    task_data = {"name": "Test Task 1"}
    print(f"Adding task to routine {routine_id}")
    # Note: The route is mounted at /api/1/tasks, but the decorator says /routines/{id}/tasks
    # Wait, in main.py: app.include_router(task_router, prefix=f"/api/{version}/tasks")
    # In routes.py: @task_router.post("/routines/{routine_id}/tasks")
    # So the full URL is /api/1/tasks/routines/{routine_id}/tasks
    
    resp = requests.post(f"{BASE_URL}/api/1/tasks/routines/{routine_id}/tasks", json=task_data, headers=headers)
    
    if resp.status_code != 201:
        print(f"Failed to create task: {resp.text}")
        return
        
    task_id = resp.json()["id"]
    print(f"Task created: {task_id}")

    # 4. Check Daily View
    print("Checking daily tasks...")
    resp = requests.get(f"{BASE_URL}/api/1/tasks/tasks/daily", headers=headers)
    daily_tasks = resp.json()
    
    found_task = False
    for group in daily_tasks:
        for t in group["tasks"]:
            if t["id"] == task_id:
                found_task = True
                print(f"Task found in daily view. Completed: {t['completed']}")
                if t['completed']:
                    print("ERROR: Task should not be completed yet.")
                    
    if not found_task:
        print("ERROR: Task not found in daily view!")
        return

    # 5. Complete Task
    print(f"Completing task {task_id}...")
    resp = requests.post(f"{BASE_URL}/api/1/tasks/tasks/{task_id}/complete", headers=headers)
    if resp.status_code != 201:
         # Note: My defined route might need to handle empty body if present, or just query params/path
         # The service.py expect task_id and user_id. 
         # The route implementation uses path param task_id.
         print(f"Failed to complete task: {resp.text}")

    # 6. Check Daily View Again
    print("Checking daily tasks (after completion)...")
    resp = requests.get(f"{BASE_URL}/api/1/tasks/tasks/daily", headers=headers)
    daily_tasks = resp.json()
    
    for group in daily_tasks:
        for t in group["tasks"]:
            if t["id"] == task_id:
                print(f"Task found. Completed: {t['completed']}")
                if not t['completed']:
                    print("ERROR: Task should be completed!")

    # 7. Undo Complete
    print(f"Undoing completion for task {task_id}...")
    resp = requests.delete(f"{BASE_URL}/api/1/tasks/tasks/{task_id}/complete", headers=headers)
    if resp.status_code != 204:
        print(f"Failed to undo completion: {resp.text}")

    # 8. Final Check
    print("Checking daily tasks (after undo)...")
    resp = requests.get(f"{BASE_URL}/api/1/tasks/tasks/daily", headers=headers)
    daily_tasks = resp.json()
    
    for group in daily_tasks:
        for t in group["tasks"]:
            if t["id"] == task_id:
                print(f"Task found. Completed: {t['completed']}")
                if t['completed']:
                    print("ERROR: Task should NOT be completed!")

    print("Verification execution finished.")

if __name__ == "__main__":
    run_verification()
