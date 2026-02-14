# server/src/tasks/service.py
from sqlmodel import select 
from sqlalchemy.exc import NoResultFound
from datetime import datetime
from sqlalchemy import func
from src.database.models import Task, Routine, CompletionTask
from .schema import TaskCreate, TaskUpdate, DailyTaskResponse, TaskResponse, RoutineDTO
from typing import List
from sqlmodel.ext.asyncio.session import AsyncSession
import uuid

class TaskService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_task_for_routine(
        self, 
        routine_id: uuid.UUID, 
        task_data: TaskCreate, 
        user_id: uuid.UUID
    ):
        """
        Create a new task for a specific routine.
        
        Steps:
        1. Verify the routine exists and belongs to the user
        2. Create the task
        3. Save and return it
        """
        # First, verify routine exists and belongs to this user
        statement = select(Routine).where(
            Routine.id == routine_id,
            Routine.user_id == user_id
        )
        result = await self.session.execute(statement)
        routine = result.scalar_one_or_none()
        
        if not routine:
            raise NoResultFound("Routine not found or access denied")

        # Create the new task
        new_task = Task(
            name=task_data.name,
            routine_id=routine_id
        )
        
        self.session.add(new_task)
        await self.session.commit()
        await self.session.refresh(new_task)
        return new_task

    async def get_daily_tasks(self, user_id: uuid.UUID, date: datetime):
        """
        Get all tasks for a specific day based on active routines.
        
        How it works:
        1. Figure out what day of week it is (1=Monday, 7=Sunday)
        2. Find all routines that are scheduled for this day
        3. For each routine, get all its tasks
        4. Check if each task was completed today
        5. Return organized data: routines with their tasks and completion status
        """
        
        # Step 1: Get current day of week (1=Monday, 7=Sunday)
        # Python's weekday() returns 0=Monday, 6=Sunday, so we add 1
        current_day = date.weekday() + 1

        # Step 2: Find routines scheduled for this day
        # The .contains() checks if current_day is in the days_of_week array
        statement = select(Routine).where(
            Routine.user_id == user_id,
            Routine.days_of_week.contains([current_day])
        )
        result = await self.session.execute(statement)
        routines = result.scalars().all()
        if not routines :
            raise NoResultFound("No routine has been created yet")



        daily_response = []
        
        # Step 3: For each routine, get tasks and check completion
        for routine in routines:
            # Get all tasks for this routine
            tasks_stmt = select(Task).where(Task.routine_id == routine.id)
            tasks_result = await self.session.execute(tasks_stmt)
            tasks = tasks_result.scalars().all()
            
            task_responses = []
            for task in tasks:
                # Step 4: Check if this task was completed TODAY
                # We need to check if a CompletionTask record exists for:
                # - This specific task
                # - This specific user
                # - Created TODAY (using date comparison)
                completion_stmt = select(CompletionTask).where(
                    CompletionTask.task_id == task.id,
                    CompletionTask.user_id == user_id,
                    func.date(CompletionTask.created_at) == date.date()
                )
                completion_result = await self.session.execute(completion_stmt)
                is_completed = completion_result.scalar_one_or_none() is not None
                
                # Add task with completion status
                task_responses.append(TaskResponse(
                    **task.model_dump(),
                    completed=is_completed
                ))
            
            # Step 5: Group tasks under their routine
            daily_response.append(DailyTaskResponse(
                routine=RoutineDTO(id=routine.id, name=routine.name),
                tasks=task_responses
            ))
            
        return daily_response

    async def complete_task(self, task_id: uuid.UUID, user_id: uuid.UUID):
        """
        Mark a task as complete for today.
        
        Steps:
        1. Verify task exists
        2. Verify task belongs to a routine owned by this user
        3. Check if already completed today (prevent duplicates)
        4. Create completion record
        """
        
        # Step 1: Get the task
        task = await self.session.get(Task, task_id)
        if not task:
            raise NoResultFound("Task not found")
        
        # Step 2: Verify the routine belongs to this user
        routine = await self.session.get(Routine, task.routine_id)
        if not routine or routine.user_id != user_id:
            raise NoResultFound("Task not found or access denied")
        
        # Step 3: Check if already completed today
        today = datetime.now().date()
        existing_stmt = select(CompletionTask).where(
            CompletionTask.task_id == task_id,
            CompletionTask.user_id == user_id,
            func.date(CompletionTask.created_at) == today
        )
        existing = (await self.session.execute(existing_stmt)).scalar_one_or_none()
        
        if existing:
            return existing  # Already completed, return existing record
        
        # Step 4: Create new completion record
        completion = CompletionTask(
            task_id=task_id, 
            user_id=user_id
        )
        self.session.add(completion)
        await self.session.commit()
        await self.session.refresh(completion)
        return completion

    async def undo_complete_task(self, task_id: uuid.UUID, user_id: uuid.UUID):
        """
        Remove completion for today (undo check mark).
        
        Steps:
        1. Find completion record for today
        2. Delete it if exists
        """
        today = datetime.now().date()
        stmt = select(CompletionTask).where(
            CompletionTask.task_id == task_id,
            CompletionTask.user_id == user_id,
            func.date(CompletionTask.created_at) == today
        )
        result = await self.session.execute(stmt)
        completion = result.scalar_one_or_none()
        
        if completion:
            await self.session.delete(completion)
            await self.session.commit()
            return True
        return False