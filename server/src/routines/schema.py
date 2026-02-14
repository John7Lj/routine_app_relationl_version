# server/src/routines/schema.py
from pydantic import BaseModel, Field
from datetime import datetime
import uuid
from typing import List, Annotated, Set
from src.tasks.schema import Task
Day = Annotated[int, Field(ge=1, le=7)]


class RoutineBase(BaseModel):
    name: str = Field(max_length=50)
    days_of_week: Set[Day] = Field(min_length=1)


class Routine(RoutineBase):
    id: uuid.UUID
    user_id: uuid.UUID
    created_at: datetime
    updated_at: datetime


class RoutineCreate(RoutineBase):
    pass


class RoutineUpdate(BaseModel):
    name: str | None = None
    days_of_week: Set[Day] | None = None


class RoutineWithTasks(Routine):
    tasks: List['Task']  