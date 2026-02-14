# server/src/tasks/routes.py
from fastapi import APIRouter, Depends, HTTPException, status
from datetime import datetime
from typing import List
from sqlmodel.ext.asyncio.session import AsyncSession
from src.database.main_db import get_session
from src.auth.dependencies import get_current_user, AccessToken, Checkrole
from src.database.models import User
from .schema import (
    TaskCreate, 
    TaskResponse, 
    DailyTaskResponse, 
    TaskCompletion,
    TaskCompletionCreate
)
from .service import TaskService
import uuid

task_router = APIRouter()
accesstoken = AccessToken()
checkrole = Checkrole(["admin", "user"])

@task_router.post(
    "/routines/{routine_id}/tasks", 
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(accesstoken), Depends(checkrole)]
)
async def create_task(
    routine_id: uuid.UUID,
    task: TaskCreate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    Create a new task for a specific routine.
    
    Example request:
    POST /routines/123e4567.../tasks
    {
        "name": "Study Math"
    }
    """
    service = TaskService(session)
    try:
        new_task = await service.create_task_for_routine(
            routine_id=routine_id,
            task_data=task,
            user_id=current_user.id
        )
        return TaskResponse(
            **new_task.model_dump(),
            completed=False  # New tasks are never completed
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@task_router.get(
    "/daily",
    response_model=List[DailyTaskResponse],
    dependencies=[Depends(accesstoken), Depends(checkrole)]
)
async def get_daily_tasks(
    date: datetime | None = None,  # Optional: defaults to today
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    Get all tasks for a specific day (defaults to today).
    
    Returns tasks grouped by routine with completion status.
    
    Example response:
    [
        {
            "routine": {"id": "...", "name": "Morning Routine"},
            "tasks": [
                {"id": "...", "name": "Exercise", "completed": true},
                {"id": "...", "name": "Meditate", "completed": false}
            ]
        }
    ]
    """
    service = TaskService(session)
    target_date = date or datetime.now()
    return await service.get_daily_tasks(
        user_id=current_user.id,
        date=target_date
    )


@task_router.post(
    "/complete",
    response_model=TaskCompletion,
    dependencies=[Depends(accesstoken), Depends(checkrole)]
)
async def complete_task(
    completion_data: TaskCompletionCreate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    Mark a task as complete for today.
    
    Example request:
    POST /tasks/complete
    {
        "task_id": "123e4567-e89b-12d3-a456-426614174000"
    }
    
    Returns the completion record with auto-generated id and timestamp.
    """
    service = TaskService(session)
    try:
        completion = await service.complete_task(
            task_id=completion_data.task_id,
            user_id=current_user.id
        )
        return TaskCompletion(
            id=completion.id,
            task_id=completion.task_id,
            user_id=completion.user_id,
            created_at=completion.created_at
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@task_router.delete(
    "/{task_id}/complete",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(accesstoken), Depends(checkrole)]
)
async def undo_complete_task(
    task_id: uuid.UUID,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    Undo task completion for today (uncheck the task).
    
    Example: DELETE /tasks/123e4567.../complete
    """
    service = TaskService(session)
    result = await service.undo_complete_task(
        task_id=task_id,
        user_id=current_user.id
    )
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Completion not found for today"
        )


