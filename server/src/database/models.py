# server/src/database/models.py
from datetime import datetime
from uuid import UUID, uuid4
from typing import List, Optional, Set
from sqlmodel import SQLModel, Field, Relationship, Column
from sqlalchemy.dialects.postgresql import INTEGER, ARRAY, UUID as PG_UUID, TIMESTAMP
from sqlalchemy import func
from src.auth.schema import FontFamily,UserRole


class User(SQLModel, table=True):
    __tablename__ = "User"
    
    id: UUID = Field(
        default_factory=uuid4,
        sa_column=Column(
            PG_UUID(as_uuid=True),
            primary_key=True,
            server_default=func.gen_random_uuid(),
            nullable=False
        )
    )
    username: str = Field(max_length=50, unique=True, nullable=False)
    first_name: str = Field(max_length=50, nullable=False)
    last_name: str = Field(max_length=50, nullable=False)
    email: str = Field(max_length=255, unique=True, nullable=False)
    password_hash: str = Field(max_length=255, nullable=False)
    is_verified: bool = Field(default=False)
    role:UserRole = Field(default=UserRole.USER)
    dark_mode: bool = Field(default=False)
    font_family: FontFamily = Field(default=FontFamily.INTER)
    profile_image: Optional[str] = Field(default=None, max_length=500)
    created_at: datetime = Field(
        sa_column=Column(TIMESTAMP, server_default=func.now(), nullable=False)
    )
    updated_at: datetime = Field(
        sa_column=Column(
            TIMESTAMP,
            server_default=func.now(),
            onupdate=func.now(),
            nullable=False
        )
    )
    
    routines: List["Routine"] = Relationship(back_populates="user",cascade_delete=True)


class Routine(SQLModel, table=True):
    __tablename__ = "Routine"
    
    id: UUID = Field(
        default_factory=uuid4,
        sa_column=Column(
            PG_UUID(as_uuid=True),
            primary_key=True,
            server_default=func.gen_random_uuid(),
            nullable=False
        )
    )
    name: str = Field(max_length=50, nullable=False)
    days_of_week: Set[int] = Field(sa_column=Column(ARRAY(INTEGER), nullable=False))
    
    created_at: datetime = Field(
        sa_column=Column(TIMESTAMP, server_default=func.now(), nullable=False)
    )
    updated_at: datetime = Field(
        sa_column=Column(
            TIMESTAMP,
            server_default=func.now(),
            onupdate=func.now(),
            nullable=False
        )
    )
    
    user_id: UUID = Field(foreign_key="User.id", nullable=False, index=True)
    
    user: Optional[User] = Relationship(back_populates="routines")
    tasks: List["Task"] = Relationship(back_populates="routine", cascade_delete=True)


class Task(SQLModel, table=True):
    __tablename__ = "Task"
    
    id: UUID = Field(
        default_factory=uuid4,
        sa_column=Column(
            PG_UUID(as_uuid=True),
            primary_key=True,
            server_default=func.gen_random_uuid(),
            nullable=False
        )
    )
    name: str = Field(max_length=50, nullable=False)
    
    created_at: datetime = Field(
        sa_column=Column(TIMESTAMP, server_default=func.now(), nullable=False)
    )
    updated_at: datetime = Field(
        sa_column=Column(
            TIMESTAMP,
            server_default=func.now(),
            onupdate=func.now(),
            nullable=False
        )
    )
    
    routine_id: UUID = Field(foreign_key="Routine.id", nullable=False, index=True)
    
    routine: Optional[Routine] = Relationship(back_populates="tasks")
    completions: List["CompletionTask"] = Relationship(
        back_populates="task",
        cascade_delete=True
    )

class CompletionTask(SQLModel, table=True):
    __tablename__ = "CompletionTask"
    
    id: UUID = Field(
        default_factory=uuid4,
        sa_column=Column(
            PG_UUID(as_uuid=True),
            primary_key=True,
            server_default=func.gen_random_uuid(),
            nullable=False
        )
    )
    task_id: UUID = Field(foreign_key="Task.id", nullable=False, index=True)
    user_id: UUID = Field(foreign_key="User.id", nullable=False, index=True)
    
    created_at: datetime = Field(
        sa_column=Column(TIMESTAMP, server_default=func.now(), nullable=False)
    )
    
    user: Optional[User] = Relationship()
    task: Optional[Task] = Relationship(back_populates="completions")