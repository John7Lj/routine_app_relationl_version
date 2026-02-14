from sqlmodel import select # Ensure select is imported
from sqlalchemy.exc import NoResultFound
from src.database.models import Routine
from .schema import RoutineCreate, RoutineUpdate
from typing import Set
from sqlmodel.ext.asyncio.session import AsyncSession
import uuid
class RoutineService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_routine(self, routine: RoutineCreate, user_id: uuid.UUID):
        new_routine_data = routine.model_dump()
        new_routine = Routine(**new_routine_data, user_id=user_id)

        try:
            self.session.add(new_routine)
            await self.session.commit()
            await self.session.refresh(new_routine)
            return new_routine
        except Exception as e:
            await self.session.rollback()
            print(f"Error creating routine: {e}")
            return None

    async def get_routine_by_id(self, id: uuid.UUID, user_id: uuid.UUID):
        try: 
            statement = select(Routine).where(Routine.id == id, Routine.user_id == user_id)
            result = await self.session.execute(statement)
            routine = result.scalar_one_or_none()
            
            if not routine:
                raise NoResultFound
            return routine
        except Exception as e:
            print(f"Error getting routine: {e}")
            return None
    

    async def get_all_routines(self, user_id: uuid.UUID):
        try:
            statement = select(Routine).where(Routine.user_id == user_id)
            result = await self.session.execute(statement)
            routines = result.scalars().all()
            return routines
        except Exception as e:
            print(f"Error getting all routines: {e}")
            return None

    

    async def update_routine(self, id: uuid.UUID, routine: RoutineUpdate, user_id: uuid.UUID):
        update_data = routine.model_dump(exclude_unset=True)

        try:
            routine_obj = await self.get_routine_by_id(id, user_id)
            if not routine_obj:
                raise NoResultFound

            for key, value in update_data.items():
                setattr(routine_obj, key, value)
            
            await self.session.commit()
            await self.session.refresh(routine_obj)
            return routine_obj
        except Exception as e:
            await self.session.rollback()
            print(f"Error updating routine: {e}")
            return None

    async def delete_routine(self, id: uuid.UUID, user_id: uuid.UUID):
        try:
            routine_obj = await self.get_routine_by_id(id, user_id)
            if not routine_obj:
                raise NoResultFound
            
            await self.session.delete(routine_obj)
            await self.session.commit()
            return True
        except Exception as e:
            await self.session.rollback()
            print(f"Error deleting routine: {e}")
            return None
    

