from fastapi import APIRouter,Depends,HTTPException,status,UploadFile,File
from fastapi.responses import JSONResponse
from .services import UserService
from src.database.main_db import get_session
from sqlmodel.ext.asyncio.session import AsyncSession
from .schema import UserCreate,UserUpdate,UpdateUserSettings,User
from .utils import url_decoding,url_encoding,verify_password,encode_token,hash_password
from src.celery.celery_tasks import bg_send_mail
from src.database.config import settings
from src.auth.schema import UserLogin,User,UpdateUserSettings,UserUpdate,UserSettings,UserBase
from src.database.models import User as UserDB
from sqlalchemy.exc import IntegrityError
from src.mail.schema import send_mail, ChangePassword
from src.database.redis import check_in_blacklist,blacklisting_token
from src.auth.utils import decode_token
import os
from pathlib import Path
from .dependencies import get_current_user,Checkrole,AccessToken,RefreshToken


# objects data 
auth_router = APIRouter()

async def get_user_service(session: AsyncSession = Depends(get_session)):
    return UserService(session)

checkrole = Checkrole(["admin","user"])
accesstoken = AccessToken()
refreshtoken = RefreshToken()

@auth_router.post("/signup",response_model=User,status_code=status.HTTP_201_CREATED)
async def register(user:UserCreate, service: UserService = Depends(get_user_service)):
    try:
        email = user.email
        if await service.get_user_by_email(email):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST
            ,detail="User already exists")
        new_user = await service.create_user(user)
        token = url_encoding(email)
        link = f"{settings.domain}/verify-email/{token}" 

        bg_send_mail.delay(rec=[email],sub="Verify your email",html_path="verify_message.html",data_var={"link": link})
        return new_user

    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,detail=str(e))










# the user must login with verified email , system wont let the user login until its email 
#verified  ??

@auth_router.post("/login",response_model=User)
async def login(user:UserLogin, service: UserService = Depends(get_user_service)):
    user_obj:UserDB= await service.get_user_by_email(user.email)
    if not user_obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="User not found")
    if not user_obj.is_verified:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="User not verified")
    if not verify_password(user.password,user_obj.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Invalid password")

    user_data ={"email":user_obj.email,"username":user_obj.username,"id":str(user_obj.id)
                  }
    acces_token = encode_token(user_data=user_data,expires_in=settings.jwt_access_expires_in)
    RefreshToken=encode_token(user_data=user_data,expires_in = settings.jwt_refresh_expires_in,is_refresh=True)

    return  JSONResponse(content={"message":"you have login successfully",
                                   "access_token":acces_token,
                                   "refresh_token":RefreshToken,
                                   "email":user_obj.email,
                                   "id":str(user_obj.id)},
                                   status_code=200)


#  resend verification link to activate the account user to login

@auth_router.post('/resend-verification-link')
async def resend_verification_link(mail:send_mail, service: UserService = Depends(get_user_service)):

    user = await service.get_user_by_email(mail.email)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="User not found")
    if user.is_verified:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="User already verified")
    token = url_encoding(mail.email)
    link = f"{settings.domain}/verify-email/{token}" 
    bg_send_mail.delay(rec=[mail.email],sub="Verify your email",html_path="verify_message.html",data_var={"link": link})
    return {"message":"Verification link sent successfully"}



# verifying email link 

@auth_router.get("/verify-email/{token}")
async def verify_email(token:str, service: UserService = Depends(get_user_service)):

    data = url_decoding(token)
    if not data:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Invalid token")
    email = data.get('email')
    token_id = data.get('id')
    if not(token_id and email) :
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Invalid token")
    if await check_in_blacklist(token_id):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Token blacklisted")
    await service.activation(email)
    await blacklisting_token(token_id)
    return {"message":"Email verified successfully"}





@auth_router.put("/update_user",response_model=User, dependencies=[Depends(accesstoken),Depends(checkrole)])
async def update_user(user_update:UserUpdate,current_user:UserDB = Depends(get_current_user), service: UserService = Depends(get_user_service)):
    try:
        email = current_user.email
        if not email:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Email not found")

        await service.update_user(email,user_update)
        return {"message":"User updated successfully"}
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,detail=str(e))

    
@auth_router.put("/update_settings",response_model=UserSettings, dependencies=[Depends(accesstoken),Depends(checkrole)])
async def update_settings(user_update:UpdateUserSettings, current_user:UserDB = Depends(get_current_user), service: UserService = Depends(get_user_service)):
    try:
        email = current_user.email
        if not email:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Email not found")

        await service.update_user(email,user_update)
        return {"message":"User updated successfully"}
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,detail=str(e))


UPLOAD_DIR = Path(__file__).resolve().parent.parent.parent / "uploads" / "profile_images"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}

@auth_router.post('/upload_profile_image', dependencies=[Depends(accesstoken),Depends(checkrole)])
async def upload_profile_image(
    file: UploadFile = File(...),
    current_user: UserDB = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
):
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"Invalid file type. Allowed: {', '.join(ALLOWED_EXTENSIONS)}")

    filename = f"{current_user.id}{ext}"
    filepath = UPLOAD_DIR / filename

    # Remove old profile image if it exists with a different extension
    for old_ext in ALLOWED_EXTENSIONS:
        old_file = UPLOAD_DIR / f"{current_user.id}{old_ext}"
        if old_file.exists() and old_file != filepath:
            old_file.unlink()

    content = await file.read()
    with open(filepath, "wb") as f:
        f.write(content)

    image_url = f"/uploads/profile_images/{filename}"
    current_user.profile_image = image_url
    session.add(current_user)
    await session.commit()
    await session.refresh(current_user)

    return {"message": "Profile image uploaded", "profile_image": image_url}

    

@auth_router.get('/me',response_model=User,
                    dependencies=[Depends(checkrole),Depends(accesstoken)])

async def get_me(user_details:UserDB=Depends(get_current_user)):
    return user_details

    
@auth_router.post('/refresh_token')
async def get_acces_by_refresh(token:dict=Depends(refreshtoken)):
    
    if token:
        new_access_token = encode_token(user_data=token['user_data'],expires_in=settings.jwt_access_expires_in)
        
        return JSONResponse(
               content ={
                  "access_token":new_access_token
             } )
    
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
                        detail='this token either expired or invalid')
     
    
@auth_router.post('/logout')
async def logout(token:dict=Depends(accesstoken)):
    try:
        if await blacklisting_token(token['jti']):
            return JSONResponse(
                content={"Message":"you have loged out successflly"},
                status_code = 200,

        )
        else:
            print('there was an erro while revoking this token ')
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,detail=str(e))

@auth_router.delete("/delete",dependencies=[Depends(accesstoken),Depends(checkrole)])
async def delete_user(current_user:UserDB = Depends(get_current_user), service: UserService = Depends(get_user_service)):
    return await service.delete_user(current_user.email)



#  reset password for not logged in user or forgot password case
@auth_router.post('/password_reset')
async def passsword_reset(Email:send_mail):
    email = Email.email
    
    user_existence = await userservice.get_user_by_email(email)
    
    if not user_existence:
        raise UserNotFound()
    
    try:
        token = url_encoding({"email":email})
        
        # Point to CLIENT URL
        link = f'{settings.domain}/reset-password/{token}'
        
        data = {"link":link}
        
        bg_send_mail.delay(rec=[email],
                            data_var=data,html_path='password_reset_link.html',
                            sub = 'Reset Email Password')
      
    except IntegrityError:
        raise UserAlreadyExists() 
    
    return JSONResponse(
        content={"message": "If the email exists, a reset link has been sent."},
        status_code=200
    )


@auth_router.post("/confirm_password/{token}")
async def confirm_password(passwords:ChangePassword
                           ,token:str, service: UserService = Depends(get_user_service), session: AsyncSession = Depends(get_session)):
    
    data = url_decoding(token)
    if not data:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Invalid token")
    email = data['email']
    token_id = data['id']
    if not (email and token_id):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Invalid token")
    """check if this link is beeing sent again to prevent it from consuming resourse """

    if await check_in_blacklist(token_id):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Token blacklisted")
    
    if not email:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Email not found")

    if not passwords.new_password==passwords.confirm_password:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Passwords do not match")
    
  

    try:
        user_exist =  await service.get_user_by_email(email)
    except IntegrityError:
        raise IntegrityError()

    new_password = hash_password(passwords.new_password)
    user_exist.password_hash = new_password
    await session.commit()
    await session.refresh(user_exist)
    
    # Only blacklist the RESET token
    await blacklisting_token(data['id'],ex=600)
    
    return JSONResponse(
            content={"message": "Password has been updated successfully"},
            status_code=status.HTTP_200_OK,
        )  


#  change password for logged in user
@auth_router.post('/change_password')
async def change_password(
    passwords: ChangePassword,
    user_data: UserDB = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
    service: UserService = Depends(get_user_service),
):
    # 1. Verify current password
    user = await service.get_user_by_email(user_data.email)
    if not user:
        raise UserNotFound()
    if not passwords.new_password==passwords.confirm_password:
        raise HTTPException(status_code=400, detail="Passwords do not match")  
    if not verify_password(passwords.current_password, user.password_hash):
        raise HTTPException(status_code=400, detail="Incorrect current password")
        
    # 2. Hash new password and update
    user.password_hash = hash_password(passwords.new_password)
    
    await session.commit()
    await session.refresh(user)
    
    return JSONResponse(
        content={"message": "Password updated successfully"},
        status_code=200
    )  
