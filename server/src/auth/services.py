from sqlmodel import select # Ensure select is imported
from sqlalchemy.exc import NoResultFound
from src.database.models import User
from .schema import UserCreate, UserUpdate
from sqlmodel.ext.asyncio.session import AsyncSession
from .utils import hash_password
from fastapi import HTTPException, status

class UserService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_user(self, user: UserCreate):
        new_user_data = user.model_dump()
        new_user_data['password_hash'] = hash_password(new_user_data.pop('password'))
        new_user = User(**new_user_data)

        try:
            self.session.add(new_user) # REMOVED await
            await self.session.commit()
            await self.session.refresh(new_user)
            return new_user
        except Exception as e:
            await self.session.rollback()
            print(e)
            return None

    async def get_user_by_email(self, email: str):
        try: 
            statement = select(User).where(User.email == email)
            # Use self.session and scalar_one_or_none()
            result = await self.session.execute(statement)
            user = result.scalar_one_or_none()
            
            if not user:
                raise NoResultFound
            return user
        except Exception as e:
            print(e)
            return None

    async def update_user(self, email: str, user: UserUpdate):
        update_data = user.model_dump(exclude_unset=True)

        try:
            user_obj = await self.get_user_by_email(email)
            if not user_obj:
                raise NoResultFound

            for key, value in update_data.items():
                setattr(user_obj, key, value)
            
            await self.session.commit()
            await self.session.refresh(user_obj)
            return user_obj
        except Exception as e:
            await self.session.rollback()
            print(e)
            return None

    async def delete_user(self, email: str):
        try:
            # ADDED await here
            user_obj = await self.get_user_by_email(email)
            if not user_obj:
                raise NoResultFound
            
            await self.session.delete(user_obj)
            await self.session.commit()
        except Exception as e:
            await self.session.rollback()
            print(e)
            return None
    
    async def activation(self,email:str):
        try:
            user_obj:User = await self.get_user_by_email(email)
            if not user_obj:
                raise NoResultFound
            if user_obj.is_verified:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="User already verified")
            user_obj.is_verified = True
            await self.session.commit()
            await self.session.refresh(user_obj)
            return user_obj
        except Exception as e:
            await self.session.rollback()
            print(e)
            return None
