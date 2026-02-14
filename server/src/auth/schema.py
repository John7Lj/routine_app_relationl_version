# server/src/auth/schema.py
from pydantic import BaseModel, Field
from datetime import datetime
import uuid
from enum import Enum


class FontFamily(str, Enum):
    INTER = "Inter"
    POPPINS = "Poppins"
    OUTFIT = "Outfit"
    SPACE_GROTESK = "Space Grotesk"
    NUNITO = "Nunito"
    PLUS_JAKARTA_SANS = "Plus Jakarta Sans"
    SYSTEM_DEFAULT = "System Default"

class UserRole(str, Enum):
    USER = "user"
    ADMIN = "admin"
    PRO = "pro_user"


class UserSettings(BaseModel):
    dark_mode: bool = Field(default=False)
    font_family: FontFamily = Field(default=FontFamily.INTER)
    role: UserRole = Field(default=UserRole.USER)
    profile_image: str | None = None


class UserBase(BaseModel):
    username: str = Field(max_length=50)
    first_name: str = Field(max_length=50)
    last_name: str = Field(max_length=50)
    email: str = Field(max_length=255)


class User(UserBase, UserSettings):
    id: uuid.UUID
    is_verified: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)


class UserCreate(UserBase):
    password: str = Field(max_length=255,min_length=8)
    model_config = {"extra": "forbid"}


class UserUpdate(BaseModel):
    username: str | None = None
    first_name: str | None = None
    last_name: str | None = None


class UserLogin(BaseModel):
    email: str = Field(max_length=255)
    password: str = Field(max_length=255,min_length=8)


class UpdateUserSettings(BaseModel):
    dark_mode: bool | None = None
    font_family: FontFamily | None = None