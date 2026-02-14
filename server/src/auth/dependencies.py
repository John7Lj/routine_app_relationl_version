from fastapi.security import HTTPBearer  
from fastapi import HTTPException, status, Request, Depends
from .utils import decode_token 
from ..database.redis import check_in_blacklist
from .services import UserService
from src.database.main_db import get_session
from sqlmodel.ext.asyncio.session import AsyncSession
from src.database.models import User

 

class HTTPToken(HTTPBearer):
    def __init__(self):
        super().__init__(auto_error=False)

    async def __call__(self, request: Request):
        credentials = await super().__call__(request)
        if not credentials:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Not authenticated",
                headers={"WWW-Authenticate": "Bearer"},
            )
        credits = credentials.credentials
        info =  decode_token(credits)
        if not info:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Not authenticated",
                headers={"WWW-Authenticate": "Bearer"},
            )
        jti = info.get('jti')
        if not jti or  await check_in_blacklist(jti):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="invalid token or token is blacklisted",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return self.is_refresh_token(info)

    def is_refresh_token(self,info:dict):
        print("this method must be overriden by access token class and refresh token class") 

class AccessToken(HTTPToken):
    def is_refresh_token(self,info:dict):
        if info.get('is_refresh'):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="invalid token cause it is refresh token",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return info 


class RefreshToken(HTTPToken):
    def is_refresh_token(self,info:dict):
        if not info.get('is_refresh'):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="invalid token cause it is access token",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return info




async def get_current_user(token:dict = Depends(AccessToken()), session: AsyncSession = Depends(get_session)):
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    email = token.get('user_data').get('email')
    if not email:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated or no email found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    userservice = UserService(session)
    user = await userservice.get_user_by_email(email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated or no user found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user 


class Checkrole:
    def __init__(self,role:list[str]):
        self.role = role

    async def __call__(self,user:User = Depends(get_current_user)):
        if not user.is_verified:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User is not verified",
            )
        if user.role not in self.role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized user not authorized to access this section",
            )
        return user 

