from pydantic import BaseModel



class send_mail(BaseModel):
    email:str
  

class ChangePassword(BaseModel):
    new_password:str
    confirm_password:str
    