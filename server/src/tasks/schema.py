# server/src/tasks/schema.py
from pydantic import BaseModel, Field
from datetime import datetime
import uuid


class TaskBase(BaseModel):
    name: str = Field(max_length=50)


class Task(TaskBase):
    id: uuid.UUID
    routine_id: uuid.UUID
    created_at: datetime
    updated_at: datetime


class TaskCreate(TaskBase):
    pass


class TaskUpdate(BaseModel):
    name: str | None = None


class TaskBatchCreate(BaseModel):
    tasks: list[TaskCreate]


class TaskResponse(Task):
    completed: bool = False


class RoutineDTO(BaseModel):
    id: uuid.UUID
    name: str


class DailyTaskResponse(BaseModel):
    routine: RoutineDTO
    tasks: list[TaskResponse]


class TaskCompletion(BaseModel):
    id: uuid.UUID
    task_id: uuid.UUID
    user_id: uuid.UUID
    created_at: datetime


class TaskCompletionCreate(BaseModel):
    task_id: uuid.UUID