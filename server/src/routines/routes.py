from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from sqlmodel.ext.asyncio.session import AsyncSession
from src.database.main_db import get_session
from src.auth.dependencies import get_current_user, AccessToken, Checkrole
from src.database.models import User
from .schema import Routine, RoutineCreate, RoutineUpdate
from .service import RoutineService
import uuid

routine_router = APIRouter()
accesstoken = AccessToken()
checkrole = Checkrole(["admin", "user"])

def get_routine_service(session: AsyncSession = Depends(get_session)):
    return RoutineService(session)

@routine_router.get("/", response_model=List[Routine], dependencies=[Depends(accesstoken), Depends(checkrole)])
async def get_routines(
    service: RoutineService = Depends(get_routine_service),
    current_user: User = Depends(get_current_user)
):
    return await service.get_all_routines(user_id=current_user.id)

@routine_router.post("/", response_model=Routine, status_code=status.HTTP_201_CREATED, dependencies=[Depends(accesstoken), Depends(checkrole)])
async def create_routine(
    routine: RoutineCreate,
    service: RoutineService = Depends(get_routine_service),
    current_user: User = Depends(get_current_user)
):
    return await service.create_routine(routine, user_id=current_user.id)

@routine_router.get("/{id}", response_model=Routine, dependencies=[Depends(accesstoken), Depends(checkrole)])
async def get_routine(
    id: uuid.UUID,
    service: RoutineService = Depends(get_routine_service),
    current_user: User = Depends(get_current_user)
):
    routine = await service.get_routine_by_id(id, user_id=current_user.id)
    if not routine:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Routine not found")
    return routine

@routine_router.put("/{id}", response_model=Routine, dependencies=[Depends(accesstoken), Depends(checkrole)])
async def update_routine(
    id: uuid.UUID,
    routine_update: RoutineUpdate,
    service: RoutineService = Depends(get_routine_service),
    current_user: User = Depends(get_current_user)
):
    updated_routine = await service.update_routine(id, routine_update, user_id=current_user.id)
    if not updated_routine:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Routine not found")
    return updated_routine

@routine_router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(accesstoken), Depends(checkrole)])
async def delete_routine(
    id: uuid.UUID,
    service: RoutineService = Depends(get_routine_service),
    current_user: User = Depends(get_current_user)
):
    result = await service.delete_routine(id, user_id=current_user.id)
    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Routine not found")
